import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from unittest.mock import patch

import pytest


class TestAbbreviateHome:
    def test_only_paths_under_home_are_abbreviated(self, hal_module, tmp_path, monkeypatch):
        home = tmp_path / "home"
        monkeypatch.setattr(Path, "home", lambda: home)

        assert hal_module.abbreviate_home(home) == "~"
        assert hal_module.abbreviate_home(home / ".zshrc") == "~/.zshrc"
        assert hal_module.abbreviate_home(tmp_path / "homely" / "x") == str(tmp_path / "homely" / "x")


class TestDotfilesSave:
    def test_save_preserves_manifest(self, hal_module, tmp_path):
        manifest = tmp_path / "hal_dotfiles.json"
        entries = {"backups": [], "links": [{"src": "a", "dest": "b"}]}
        manifest.write_text(json.dumps(entries))

        dotfiles = hal_module.Dotfiles(manifest)
        assert dotfiles.data == entries
        dotfiles.save()

        assert json.loads(manifest.read_text()) == entries


class TestDotfilesMutation:
    """upsert and remove are the only writes to the manifest's entry lists."""

    @staticmethod
    def _dotfiles(hal_module, tmp_path, entries):
        manifest = tmp_path / "hal_dotfiles.json"
        manifest.write_text(json.dumps(entries))
        return hal_module.Dotfiles(manifest)

    def test_upsert_adds_a_missing_entry(self, hal_module, tmp_path):
        dotfiles = self._dotfiles(hal_module, tmp_path, {"backups": [], "links": []})

        dotfiles.upsert("links", "a", "b")

        assert dotfiles.data["links"] == [{"src": "a", "dest": "b"}]
        assert list(dotfiles.data["links"][0]) == ["src", "dest"]

    def test_upsert_repoints_an_existing_entry(self, hal_module, tmp_path):
        dotfiles = self._dotfiles(hal_module, tmp_path, {"backups": [], "links": [{"src": "a", "dest": "old"}]})

        dotfiles.upsert("links", "a", "new")

        assert dotfiles.data["links"] == [{"src": "a", "dest": "new"}]

    def test_remove_drops_the_entry(self, hal_module, tmp_path):
        entries = {"backups": [], "links": [{"src": "a", "dest": "b"}, {"src": "c", "dest": "d"}]}
        dotfiles = self._dotfiles(hal_module, tmp_path, entries)

        dotfiles.remove("links", dotfiles.data["links"][0])

        assert dotfiles.data["links"] == [{"src": "c", "dest": "d"}]


class TestValidatePath:
    def test_valid_path_under_home(self, hal_instance, tmp_path):
        # A real ~/.zshrc may be a symlink into another checkout, which resolves outside both roots
        home = tmp_path.resolve()
        with patch("pathlib.Path.home", return_value=home):
            hal_instance._validate_path(home / ".zshrc")

    def test_valid_path_under_repo_root(self, hal_instance, hal_module):
        path = Path(f"{hal_module.Settings.REPO_ROOT}/dotfiles/.zshrc")
        hal_instance._validate_path(path)

    def test_path_traversal_outside_home(self, hal_instance, hal_module):
        home = str(Path.home())
        path = Path(f"{home}/../../etc/passwd")
        with pytest.raises(hal_module.PathNotAllowedError):
            hal_instance._validate_path(path)

    def test_path_to_etc(self, hal_instance, hal_module):
        with pytest.raises(hal_module.PathNotAllowedError):
            hal_instance._validate_path(Path("/etc/crontab"))

    def test_path_traversal_in_template_expansion(self, hal_instance, hal_module):
        with pytest.raises(hal_module.PathNotAllowedError):
            hal_instance._expand_template("{{HOME}}/../../etc/crontab")

    def test_normal_template_expansion(self, hal_instance, tmp_path):
        home = tmp_path.resolve()
        with patch("pathlib.Path.home", return_value=home):
            assert hal_instance._expand_template("{{HOME}}/.zshrc") == home / ".zshrc"

    def test_sibling_directory_sharing_home_prefix(self, hal_instance, hal_module, tmp_path):
        """A sibling whose name merely starts with the home directory's name is not under it.

        Both roots are pinned under tmp_path because CI checks the repo out inside
        $HOME, where a real sibling of the repo root is legitimately under home.
        """
        home = (tmp_path / "home").resolve()
        with (
            patch("pathlib.Path.home", return_value=home),
            patch.object(hal_module.Settings, "REPO_ROOT", (tmp_path / "repo").resolve()),
        ):
            hal_instance._validate_path(Path(f"{home}/inside/stuff"))
            with pytest.raises(hal_module.PathNotAllowedError):
                hal_instance._validate_path(Path(f"{home}-elsewhere/stuff"))

    def test_sibling_directory_sharing_repo_root_prefix(self, hal_instance, hal_module, tmp_path):
        repo_root = (tmp_path / "repo").resolve()
        with (
            patch("pathlib.Path.home", return_value=(tmp_path / "home").resolve()),
            patch.object(hal_module.Settings, "REPO_ROOT", repo_root),
        ):
            hal_instance._validate_path(Path(f"{repo_root}/inside/stuff"))
            with pytest.raises(hal_module.PathNotAllowedError):
                hal_instance._validate_path(Path(f"{repo_root}-elsewhere/stuff"))

    def test_home_itself_is_valid(self, hal_instance):
        hal_instance._validate_path(Path.home())

    def test_copy_entry_rejects_an_unsafe_dest_even_when_src_is_missing(self, hal_instance, hal_module, tmp_path, monkeypatch):
        """Both paths of an entry are expanded and checked before the engine looks at either."""
        monkeypatch.setattr(Path, "home", lambda: tmp_path)

        with pytest.raises(hal_module.PathNotAllowedError):
            hal_instance._copy_entry({"src": str(tmp_path / "missing"), "dest": "/etc/hal-test"})


class TestUpdateSanitization:
    def test_extra_args_are_quoted(self, hal_instance, monkeypatch):
        """extra_args with shell metacharacters must be quoted."""
        commands_run = []

        def mock_run(command, *, cwd=None, verbose=True):  # noqa: ARG001 unused-function-argument
            commands_run.append(command)
            return 0

        monkeypatch.setattr("shutil.which", lambda _cmd: "/opt/homebrew/bin/ansible")
        hal_instance._run = mock_run

        ns = argparse.Namespace(func=hal_instance.update, extra_args=["--tags", "foo;rm -rf ~"])
        hal_instance.update(ns)

        ansible_cmd = next(c for c in commands_run if "ansible-playbook" in c)
        assert "'foo;rm -rf ~'" in ansible_cmd


class TestUpdateFailurePropagation:
    """update exits non-zero when git pull or the playbook run fails."""

    @staticmethod
    def _install_mocks(hal_instance, monkeypatch, failing_command):
        def mock_run(command, *, cwd=None, verbose=True):  # noqa: ARG001 unused-function-argument
            return 1 if failing_command in command else 0

        monkeypatch.setattr("shutil.which", lambda _cmd: "/opt/homebrew/bin/ansible")
        hal_instance._run = mock_run

    def test_git_pull_failure_exits(self, hal_instance, monkeypatch):
        self._install_mocks(hal_instance, monkeypatch, "git pull")

        ns = argparse.Namespace(func=hal_instance.update, extra_args=[])
        with pytest.raises(SystemExit) as excinfo:
            hal_instance.update(ns)

        assert excinfo.value.code == 1

    def test_playbook_failure_exits(self, hal_instance, monkeypatch):
        self._install_mocks(hal_instance, monkeypatch, "ansible-playbook")

        ns = argparse.Namespace(func=hal_instance.update, extra_args=[])
        with pytest.raises(SystemExit) as excinfo:
            hal_instance.update(ns)

        assert excinfo.value.code == 1


class TestUpdateAnsibleCheck:
    """update refuses a non-Homebrew ansible before touching git, and skips the check when none is installed."""

    def test_non_homebrew_ansible_exits(self, hal_instance, monkeypatch):
        commands_run = []

        def mock_run(command, *, cwd=None, verbose=True):  # noqa: ARG001 unused-function-argument
            commands_run.append(command)
            return 0

        monkeypatch.setattr("shutil.which", lambda _cmd: "/usr/local/bin/ansible")
        hal_instance._run = mock_run

        ns = argparse.Namespace(func=hal_instance.update, extra_args=[])
        with pytest.raises(SystemExit) as excinfo:
            hal_instance.update(ns)

        assert excinfo.value.code == 1
        assert commands_run == []

    def test_missing_ansible_skips_check(self, hal_instance, monkeypatch):
        commands_run = []

        def mock_run(command, *, cwd=None, verbose=True):  # noqa: ARG001 unused-function-argument
            commands_run.append(command)
            return 0

        monkeypatch.setattr("shutil.which", lambda _cmd: None)
        hal_instance._run = mock_run

        ns = argparse.Namespace(func=hal_instance.update, extra_args=[])
        hal_instance.update(ns)

        assert "git pull" in commands_run


class TestUpdateWorkingDirectory:
    """update runs git in the repo root and ansible-playbook in playbooks/ without changing the process's own directory."""

    def test_commands_run_in_their_directories(self, hal_instance, hal_module, monkeypatch):
        commands_run = []

        def mock_run(command, *, cwd=None, verbose=True):  # noqa: ARG001 unused-function-argument
            commands_run.append((command, cwd))
            return 0

        monkeypatch.setattr("shutil.which", lambda _cmd: "/opt/homebrew/bin/ansible")
        hal_instance._run = mock_run
        cwd_before = Path.cwd()

        ns = argparse.Namespace(func=hal_instance.update, extra_args=[])
        hal_instance.update(ns)

        repo_root = hal_module.Settings.REPO_ROOT
        assert commands_run == [
            ("git pull", repo_root),
            ("ansible-playbook site.yml -v", repo_root / "playbooks"),
        ]
        assert Path.cwd() == cwd_before


class TestUserFilenameValidation:
    def test_link_validates_filename(self, hal_instance, hal_module, tmp_path):
        ns = argparse.Namespace(filename=Path("../../../etc/passwd"))
        with patch("pathlib.Path.cwd", return_value=tmp_path), pytest.raises(hal_module.PathNotAllowedError):
            hal_instance.link(ns)


class TestLink:
    @staticmethod
    def _manifest(hal_instance, hal_module, path):
        path.write_text(json.dumps({"backups": [], "links": []}))
        hal_instance.dotfiles = hal_module.Dotfiles(path)

    def test_moves_a_file_under_home_into_dotfiles_and_links_it_back(self, hal_instance, hal_module, tmp_path, monkeypatch):
        home = tmp_path / "home"
        (home / ".config").mkdir(parents=True)
        (home / ".config" / "app.toml").write_text("x")
        repo = tmp_path / "repo"
        monkeypatch.setattr(Path, "home", lambda: home)
        monkeypatch.setattr(hal_module.Settings, "REPO_ROOT", repo)
        monkeypatch.setattr(hal_module.Settings, "DOTFILES_ROOT", repo / "dotfiles")
        monkeypatch.chdir(home)
        self._manifest(hal_instance, hal_module, tmp_path / "hal_dotfiles.json")

        hal_instance.link(argparse.Namespace(filename=Path(".config/app.toml")))

        assert (repo / "dotfiles" / ".config" / "app.toml").read_text() == "x"
        assert (home / ".config" / "app.toml").readlink() == repo / "dotfiles" / ".config" / "app.toml"
        assert hal_instance.dotfiles.data["links"] == [{"src": "{{REPO_ROOT}}/dotfiles/.config/app.toml", "dest": "{{HOME}}/.config/app.toml"}]

    def test_sibling_of_home_is_not_treated_as_inside_it(self, hal_instance, hal_module, tmp_path, monkeypatch):
        """A path that merely shares home's prefix is outside it, so it lands under dotfiles/ by bare name."""
        home = tmp_path / "home"
        home.mkdir()
        (tmp_path / "homely").mkdir()
        (tmp_path / "homely" / "note.txt").write_text("x")
        monkeypatch.setattr(Path, "home", lambda: home)
        monkeypatch.setattr(hal_module.Settings, "REPO_ROOT", tmp_path)
        monkeypatch.setattr(hal_module.Settings, "DOTFILES_ROOT", tmp_path / "dotfiles")
        monkeypatch.chdir(tmp_path)
        self._manifest(hal_instance, hal_module, tmp_path / "hal_dotfiles.json")

        hal_instance.link(argparse.Namespace(filename=Path("homely/note.txt")))

        assert (tmp_path / "dotfiles" / "note.txt").read_text() == "x"
        assert hal_instance.dotfiles.data["links"] == [{"src": "{{REPO_ROOT}}/dotfiles/note.txt", "dest": str(tmp_path / "homely" / "note.txt")}]


class TestUnlink:
    """unlink reverses a link entry, whether the entry names a file or a directory."""

    @staticmethod
    def _link_entry(hal_instance, hal_module, tmp_path, entry):
        """Point the manifest at a temp file and register one link entry as templates."""
        manifest = tmp_path / "hal_dotfiles.json"
        manifest.write_text(json.dumps({"backups": [], "links": [entry]}))
        hal_instance.dotfiles = hal_module.Dotfiles(manifest)

    def test_moves_directory_back_to_dest(self, hal_instance, hal_module, tmp_path):
        """A directory entry is restored whole, which shutil.copy2 could never do."""
        src = tmp_path / "dotfiles" / "rules"
        src.mkdir(parents=True)
        (src / "managed.md").write_text("from repo")

        dest = tmp_path / "rules"
        dest.symlink_to(src)

        self._link_entry(hal_instance, hal_module, tmp_path, {"src": "{{HOME}}/dotfiles/rules/", "dest": "{{HOME}}/rules/"})

        with patch.object(hal_instance, "_expand_template", side_effect=lambda t: Path(t.replace("{{HOME}}", str(tmp_path)))):
            hal_instance.unlink(argparse.Namespace(filename=dest))

        assert dest.is_dir()
        assert not dest.is_symlink()
        assert (dest / "managed.md").read_text() == "from repo"
        assert not src.exists()
        assert hal_instance.dotfiles.data["links"] == []

    def test_moves_file_back_to_dest(self, hal_instance, hal_module, tmp_path):
        """The single-file case the old copy2 handled keeps working under shutil.move."""
        src = tmp_path / "dotfiles" / ".zshrc"
        src.parent.mkdir(parents=True)
        src.write_text("from repo")

        dest = tmp_path / ".zshrc"
        dest.symlink_to(src)

        self._link_entry(hal_instance, hal_module, tmp_path, {"src": "{{HOME}}/dotfiles/.zshrc", "dest": "{{HOME}}/.zshrc"})

        with patch.object(hal_instance, "_expand_template", side_effect=lambda t: Path(t.replace("{{HOME}}", str(tmp_path)))):
            hal_instance.unlink(argparse.Namespace(filename=dest))

        assert not dest.is_symlink()
        assert dest.read_text() == "from repo"
        assert not src.exists()
        assert hal_instance.dotfiles.data["links"] == []

    def test_refuses_to_replace_real_directory(self, hal_instance, hal_module, tmp_path):
        """A real directory at dest is what sync refused to link, so unlink leaves it alone."""
        src = tmp_path / "dotfiles" / "rules"
        src.mkdir(parents=True)
        (src / "managed.md").write_text("from repo")

        dest = tmp_path / "rules"
        dest.mkdir()
        (dest / "unmanaged.md").write_text("preserve me")

        entry = {"src": "{{HOME}}/dotfiles/rules/", "dest": "{{HOME}}/rules/"}
        self._link_entry(hal_instance, hal_module, tmp_path, entry)

        with patch.object(hal_instance, "_expand_template", side_effect=lambda t: Path(t.replace("{{HOME}}", str(tmp_path)))):
            hal_instance.unlink(argparse.Namespace(filename=dest))

        assert sorted(p.name for p in dest.iterdir()) == ["unmanaged.md"]
        assert (src / "managed.md").read_text() == "from repo"
        assert hal_instance.dotfiles.data["links"] == [entry]

    def test_matches_entry_dest_with_trailing_slash(self, hal_instance, hal_module, tmp_path):
        """Directory entries are hand-written with a trailing slash the typed path never has."""
        src = tmp_path / "dotfiles" / "rules"
        src.mkdir(parents=True)
        (src / "managed.md").write_text("from repo")

        dest = tmp_path / "rules"
        dest.symlink_to(src)

        self._link_entry(hal_instance, hal_module, tmp_path, {"src": "{{HOME}}/dotfiles/rules/", "dest": "{{HOME}}/rules/"})

        with patch.object(hal_instance, "_expand_template", side_effect=lambda t: Path(t.replace("{{HOME}}", str(tmp_path)))):
            hal_instance.unlink(argparse.Namespace(filename=tmp_path / "rules"))

        assert hal_instance.dotfiles.data["links"] == []

    def test_matches_entry_from_relative_filename(self, hal_instance, hal_module, tmp_path, monkeypatch):
        """A bare name is resolved against the current directory, not against the home directory."""
        src = tmp_path / "dotfiles" / "rules"
        src.mkdir(parents=True)
        (src / "managed.md").write_text("from repo")

        dest = tmp_path / "sub" / "rules"
        dest.parent.mkdir()
        dest.symlink_to(src)

        self._link_entry(hal_instance, hal_module, tmp_path, {"src": "{{HOME}}/dotfiles/rules/", "dest": "{{HOME}}/sub/rules"})

        monkeypatch.chdir(dest.parent)
        with patch.object(hal_instance, "_expand_template", side_effect=lambda t: Path(t.replace("{{HOME}}", str(tmp_path)))):
            hal_instance.unlink(argparse.Namespace(filename=Path("rules")))

        assert hal_instance.dotfiles.data["links"] == []

    def test_matches_entry_from_tilde_filename(self, hal_instance, hal_module, tmp_path, monkeypatch):
        """A quoted ~/ reaches hal unexpanded, since the shell never saw it."""
        src = tmp_path / "dotfiles" / "rules"
        src.mkdir(parents=True)
        (src / "managed.md").write_text("from repo")

        dest = tmp_path / "rules"
        dest.symlink_to(src)

        self._link_entry(hal_instance, hal_module, tmp_path, {"src": "{{HOME}}/dotfiles/rules/", "dest": "{{HOME}}/rules/"})

        monkeypatch.setenv("HOME", str(tmp_path))
        with patch.object(hal_instance, "_expand_template", side_effect=lambda t: Path(t.replace("{{HOME}}", str(tmp_path)))):
            hal_instance.unlink(argparse.Namespace(filename=Path("~/rules/")))

        assert hal_instance.dotfiles.data["links"] == []

    def test_reports_path_no_entry_covers(self, hal_instance, hal_module, tmp_path, capsys):
        """A path outside the manifest leaves both the manifest and the filesystem alone."""
        src = tmp_path / "dotfiles" / "rules"
        src.mkdir(parents=True)
        (src / "managed.md").write_text("from repo")

        dest = tmp_path / "rules"
        dest.symlink_to(src)

        entry = {"src": "{{HOME}}/dotfiles/rules/", "dest": "{{HOME}}/rules/"}
        self._link_entry(hal_instance, hal_module, tmp_path, entry)

        with patch.object(hal_instance, "_expand_template", side_effect=lambda t: Path(t.replace("{{HOME}}", str(tmp_path)))):
            hal_instance.unlink(argparse.Namespace(filename=tmp_path / "unmanaged"))

        assert "not found in manifest:" in capsys.readouterr().out
        assert hal_instance.dotfiles.data["links"] == [entry]
        assert dest.is_symlink()
        assert (src / "managed.md").read_text() == "from repo"


class TestMirror:
    """Mirror works on expanded paths and needs only a reporter."""

    def test_copy_reports_through_say(self, hal_module, tmp_path):
        said = []
        src = tmp_path / "src.txt"
        src.write_text("content")
        dest = tmp_path / "dest.txt"

        hal_module.Mirror(say=said.append).copy(src, dest)

        assert dest.read_text() == "content"
        assert said == [f"copy {src} -> {dest}"]

    def test_find_orphans_needs_no_reporter(self, hal_module, tmp_path):
        src = tmp_path / "src"
        src.mkdir()
        (src / "keep.txt").write_text("k")
        dest = tmp_path / "dest"
        dest.mkdir()
        (dest / "keep.txt").write_text("k")
        (dest / "gone.txt").write_text("g")

        assert hal_module.Mirror.find_orphans(src, dest) == [dest / "gone.txt"]


class TestMirrorLink:
    """Mirror.link never destroys a real directory unless forced."""

    def test_refuses_to_replace_real_directory(self, hal_instance, tmp_path):
        """A real directory at dest is left alone, so unmanaged files survive."""
        src = tmp_path / "src"
        src.mkdir()
        (src / "managed.md").write_text("from repo")

        dest = tmp_path / "dest"
        dest.mkdir()
        (dest / "unmanaged.md").write_text("preserve me")

        hal_instance.mirror.link(src, dest)

        assert not dest.is_symlink()
        assert (dest / "unmanaged.md").read_text() == "preserve me"

    def test_force_replaces_real_directory(self, hal_instance, tmp_path):
        """--force is the explicit opt-in to discard the directory and link."""
        src = tmp_path / "src"
        src.mkdir()
        (src / "managed.md").write_text("from repo")

        dest = tmp_path / "dest"
        dest.mkdir()
        (dest / "unmanaged.md").write_text("discard me")

        hal_instance.mirror.link(src, dest, force=True)

        assert dest.is_symlink()
        assert dest.resolve() == src.resolve()

    def test_replaces_real_file_without_force(self, hal_instance, tmp_path):
        """A single file at dest is still adopted, which is how a fresh machine links up."""
        src = tmp_path / "src.txt"
        src.write_text("from repo")

        dest = tmp_path / "dest.txt"
        dest.write_text("pre-existing")

        hal_instance.mirror.link(src, dest)

        assert dest.is_symlink()
        assert dest.read_text() == "from repo"

    def test_relinks_existing_symlink_without_force(self, hal_instance, tmp_path):
        """A stale symlink at dest is repointed, since nothing is destroyed."""
        src = tmp_path / "src"
        src.mkdir()

        stale = tmp_path / "stale"
        stale.mkdir()

        dest = tmp_path / "dest"
        dest.symlink_to(stale)

        hal_instance.mirror.link(src, dest)

        assert dest.is_symlink()
        assert dest.resolve() == src.resolve()


class TestCopyEntryMerge:
    """_copy_entry merges directories instead of replacing them."""

    def test_preserves_dest_only_files(self, hal_instance, tmp_path):
        """Files in dest that don't exist in src survive the sync."""
        src = tmp_path / "src"
        src.mkdir()
        (src / "from_src.txt").write_text("source content")

        dest = tmp_path / "dest"
        dest.mkdir()
        (dest / "dest_only.txt").write_text("preserve me")

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert (dest / "from_src.txt").read_text() == "source content"
        assert (dest / "dest_only.txt").read_text() == "preserve me"

    def test_overwrites_matching_files(self, hal_instance, tmp_path):
        """Files present in both src and dest get overwritten by src."""
        src = tmp_path / "src"
        src.mkdir()
        (src / "shared.txt").write_text("updated")

        dest = tmp_path / "dest"
        dest.mkdir()
        (dest / "shared.txt").write_text("old")

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert (dest / "shared.txt").read_text() == "updated"

    def test_merges_nested_directories(self, hal_instance, tmp_path):
        """Nested subdirectories are merged, not replaced."""
        src = tmp_path / "src" / "sub"
        src.mkdir(parents=True)
        (src / "new.txt").write_text("new")

        dest = tmp_path / "dest" / "sub"
        dest.mkdir(parents=True)
        (dest / "existing.txt").write_text("keep")

        copy_entry = {"src": str(tmp_path / "src"), "dest": str(tmp_path / "dest")}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert (tmp_path / "dest" / "sub" / "new.txt").read_text() == "new"
        assert (tmp_path / "dest" / "sub" / "existing.txt").read_text() == "keep"

    def test_creates_dest_if_missing(self, hal_instance, tmp_path):
        """Copies work when the dest directory doesn't exist yet."""
        src = tmp_path / "src"
        src.mkdir()
        (src / "file.txt").write_text("content")

        dest = tmp_path / "dest"

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert (dest / "file.txt").read_text() == "content"

    def test_single_file_copy_still_overwrites(self, hal_instance, tmp_path):
        """Non-directory copies still do a straight overwrite."""
        src = tmp_path / "src.txt"
        src.write_text("new content")

        dest = tmp_path / "dest.txt"
        dest.write_text("old content")

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert dest.read_text() == "new content"

    def test_skips_ignored_single_file(self, hal_instance, tmp_path, capsys):
        """Ignore patterns apply to single-file copies, not just directory trees."""
        src = tmp_path / ".DS_Store"
        src.write_text("junk")
        dest = tmp_path / "dest" / ".DS_Store"

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert not dest.exists()
        assert f"ignored {src}" in capsys.readouterr().out

    def test_skips_ignored_glob_match(self, hal_instance, tmp_path, capsys):
        """Ignore patterns apply to files matched by a glob entry, silently since the manifest never named them."""
        src = tmp_path / "src"
        src.mkdir()
        (src / "keep.log").write_text("keep")
        (src / ".DS_Store").write_text("junk")

        dest = tmp_path / "dest"
        dest.mkdir()

        copy_entry = {"src": str(src / "*"), "dest": str(dest / "*")}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert (dest / "keep.log").read_text() == "keep"
        assert not (dest / ".DS_Store").exists()
        assert f"ignored {src / '.DS_Store'}" not in capsys.readouterr().out

    def test_patterns_are_glob_matched(self, hal_instance, hal_module, tmp_path):
        """Patterns are globs, not literal names."""
        src = tmp_path / "src"
        src.mkdir()
        (src / "notes.tmp").write_text("scratch")
        (src / "real.txt").write_text("content")

        dest = tmp_path / "dest"

        copy_entry = {"src": str(src), "dest": str(dest)}
        with (
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_module.Settings, "IGNORE_PATTERNS", ("*.tmp",)),
        ):
            hal_instance._copy_entry(copy_entry)

        assert (dest / "real.txt").read_text() == "content"
        assert not (dest / "notes.tmp").exists()

    def test_skips_ds_store(self, hal_instance, tmp_path):
        """.DS_Store files in src are not copied to dest."""
        src = tmp_path / "src"
        src.mkdir()
        (src / ".DS_Store").write_text("junk")
        (src / "real.txt").write_text("content")

        dest = tmp_path / "dest"

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert (dest / "real.txt").exists()
        assert not (dest / ".DS_Store").exists()

    def test_overwrites_readonly_dest_file(self, hal_instance, tmp_path):
        """Re-running a copy overwrites read-only dest files (e.g. git objects)."""
        src = tmp_path / "src"
        src.mkdir()
        (src / "object").write_text("new content")

        dest = tmp_path / "dest"
        dest.mkdir()
        dest_file = dest / "object"
        dest_file.write_text("old content")
        dest_file.chmod(0o444)

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert dest_file.read_text() == "new content"

    def test_overwrites_readonly_single_file(self, hal_instance, tmp_path):
        """A single-file copy overwrites a read-only dest file, like the directory branch does."""
        src = tmp_path / "src.txt"
        src.write_text("new content")

        dest = tmp_path / "dest.txt"
        dest.write_text("old")
        dest.chmod(0o444)

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert dest.read_text() == "new content"

    def test_skips_pycache_directory(self, hal_instance, tmp_path):
        """__pycache__ directories in src are not copied to dest."""
        src = tmp_path / "src"
        (src / "__pycache__").mkdir(parents=True)
        (src / "__pycache__" / "mod.pyc").write_text("junk")
        (src / "real.txt").write_text("content")

        dest = tmp_path / "dest"

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert (dest / "real.txt").exists()
        assert not (dest / "__pycache__").exists()

    def test_skips_node_modules_directory(self, hal_instance, tmp_path):
        """node_modules directories in src are not copied to dest."""
        src = tmp_path / "src"
        (src / "node_modules").mkdir(parents=True)
        (src / "node_modules" / "pkg.js").write_text("junk")
        (src / "real.txt").write_text("content")

        dest = tmp_path / "dest"

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert (dest / "real.txt").exists()
        assert not (dest / "node_modules").exists()


class TestSkipUnchanged:
    """Files whose size and mtime already match at dest are not rewritten (avoids Dropbox re-sync churn)."""

    @staticmethod
    def _match_mtime(src, dest):
        os.utime(dest, ns=(src.stat().st_atime_ns, src.stat().st_mtime_ns))

    def test_skips_single_file_when_size_and_mtime_match(self, hal_instance, tmp_path):
        """Same size + mtime means no rewrite, proven by dest keeping different content."""
        src = tmp_path / "src.txt"
        src.write_text("AAAA")
        dest = tmp_path / "dest.txt"
        dest.write_text("BBBB")
        self._match_mtime(src, dest)

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert dest.read_text() == "BBBB"

    def test_copies_when_mtime_differs(self, hal_instance, tmp_path):
        """Same size but different mtime still copies."""
        src = tmp_path / "src.txt"
        src.write_text("AAAA")
        dest = tmp_path / "dest.txt"
        dest.write_text("BBBB")
        os.utime(dest, ns=(src.stat().st_atime_ns, src.stat().st_mtime_ns + 1_000_000_000))

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert dest.read_text() == "AAAA"

    def test_copies_when_size_differs(self, hal_instance, tmp_path):
        """Same mtime but different size still copies."""
        src = tmp_path / "src.txt"
        src.write_text("AAAA")
        dest = tmp_path / "dest.txt"
        dest.write_text("BB")
        self._match_mtime(src, dest)

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert dest.read_text() == "AAAA"

    def test_skips_unchanged_files_inside_directory(self, hal_instance, tmp_path):
        """Directory copies skip unchanged files but still copy changed ones."""
        src = tmp_path / "src"
        src.mkdir()
        (src / "same.txt").write_text("AAAA")
        (src / "changed.txt").write_text("new content")

        dest = tmp_path / "dest"
        dest.mkdir()
        (dest / "same.txt").write_text("BBBB")
        self._match_mtime(src / "same.txt", dest / "same.txt")
        (dest / "changed.txt").write_text("old content")

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert (dest / "same.txt").read_text() == "BBBB"
        assert (dest / "changed.txt").read_text() == "new content"

    def test_skips_readonly_unchanged_file_without_chmod(self, hal_instance, tmp_path):
        """Unchanged read-only files (e.g. git objects) are left alone, mode intact."""
        src = tmp_path / "src"
        src.mkdir()
        (src / "object").write_text("AAAA")

        dest = tmp_path / "dest"
        dest.mkdir()
        dest_file = dest / "object"
        dest_file.write_text("BBBB")
        self._match_mtime(src / "object", dest_file)
        dest_file.chmod(0o444)

        copy_entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(copy_entry)

        assert dest_file.read_text() == "BBBB"
        assert dest_file.stat().st_mode & 0o777 == 0o444

    def test_skips_copystat_on_directory_that_already_matches(self, hal_module, tmp_path):
        """A matching directory keeps its metadata untouched, since copystat would still change its ctime."""
        src = tmp_path / "src"
        (src / "sub").mkdir(parents=True)
        (src / "sub" / "a.txt").write_text("AAAA")
        dest = tmp_path / "dest"
        mirror = hal_module.Mirror(say=lambda _: None)

        mirror.copy(src, dest)
        with patch.object(hal_module.shutil, "copystat", wraps=shutil.copystat) as copystat:
            mirror.copy(src, dest)

        assert (dest / "sub").stat().st_mtime_ns == (src / "sub").stat().st_mtime_ns
        copystat.assert_not_called()

    def test_reports_directory_unchanged_when_no_file_copied(self, hal_module, tmp_path):
        """A directory whose files all match reports unchanged; one changed file reports the copy count."""
        said = []
        src = tmp_path / "src"
        src.mkdir()
        (src / "a.txt").write_text("AAAA")
        dest = tmp_path / "dest"
        mirror = hal_module.Mirror(say=said.append)

        mirror.copy(src, dest)
        mirror.copy(src, dest)
        (src / "a.txt").write_text("changed")
        mirror.copy(src, dest)

        assert said == [
            f"copy {src}/ -> {dest}/ (1 file)\n./a.txt",
            f"unchanged {src}/",
            f"copy {src}/ -> {dest}/ (1 file)\n./a.txt",
        ]

    def test_lists_copied_files_up_to_limit(self, hal_module, tmp_path):
        """A directory copy of at most LISTED_COPIES files names each under the summary; more stays a count."""
        said = []
        src = tmp_path / "src"
        (src / "sub").mkdir(parents=True)
        (src / "a.txt").write_text("A")
        (src / "sub" / "b.txt").write_text("B")
        dest = tmp_path / "dest"
        mirror = hal_module.Mirror(say=said.append)

        mirror.copy(src, dest)
        for index in range(hal_module.Settings.LISTED_COPIES + 1):
            (src / f"{index}.txt").write_text("X")
        mirror.copy(src, dest)

        assert said == [
            f"copy {src}/ -> {dest}/ (2 files)\n./a.txt\n./sub/b.txt",
            f"copy {src}/ -> {dest}/ ({hal_module.Settings.LISTED_COPIES + 1} files)",
        ]

    def test_reports_new_empty_directory_as_copy(self, hal_module, tmp_path):
        """A directory created at dest counts as a copy even with no files in it."""
        said = []
        src = tmp_path / "src"
        src.mkdir()
        dest = tmp_path / "dest"

        hal_module.Mirror(say=said.append).copy(src, dest)

        assert dest.is_dir()
        assert said == [f"copy {src}/ -> {dest}/ (0 files)"]

    def test_colors_bulk_copy_count_on_terminal(self, hal_module, tmp_path, monkeypatch):
        """On a terminal the copy count turns yellow at BULK_COPY_WARN files and bold red at BULK_COPY_ALARM."""
        monkeypatch.delenv("NO_COLOR", raising=False)
        monkeypatch.setattr(hal_module.sys.stdout, "isatty", lambda: True)
        said = []
        mirror = hal_module.Mirror(say=said.append)
        for count in (hal_module.Settings.BULK_COPY_WARN - 1, hal_module.Settings.BULK_COPY_WARN, hal_module.Settings.BULK_COPY_ALARM):
            src = tmp_path / f"src{count}"
            src.mkdir()
            for index in range(count):
                (src / f"{index}.txt").write_text("X")
            mirror.copy(src, tmp_path / f"dest{count}")

        first_lines = [message.split("\n")[0] for message in said]
        assert first_lines[0].endswith(f" ({hal_module.Settings.BULK_COPY_WARN - 1} files)")
        assert first_lines[1].endswith(f" \033[33m({hal_module.Settings.BULK_COPY_WARN} files)\033[0m")
        assert first_lines[2].endswith(f" \033[1;31m({hal_module.Settings.BULK_COPY_ALARM} files)\033[0m")

    def test_no_color_keeps_terminal_output_plain(self, hal_module, tmp_path, monkeypatch):
        """NO_COLOR turns color off even on a terminal."""
        monkeypatch.setenv("NO_COLOR", "1")
        monkeypatch.setattr(hal_module.sys.stdout, "isatty", lambda: True)
        said = []
        src = tmp_path / "src"
        src.mkdir()
        dest = tmp_path / "dest"

        hal_module.Mirror(say=said.append).copy(src, dest)

        assert said == [f"copy {src}/ -> {dest}/ (0 files)"]


class TestCopyEntryGlob:
    """_copy_entry expands a single `*`, copying each match with the star spliced into dest."""

    def test_pattern_copies_each_match(self, hal_instance, tmp_path):
        """Each file matching the src pattern is copied; non-matching files are left alone."""
        src_dir = tmp_path / "projects"
        src_dir.mkdir()
        (src_dir / "acme.code-workspace").write_text("acme")
        (src_dir / "beta.code-workspace").write_text("beta")
        (src_dir / "notes.txt").write_text("ignore me")

        dest_dir = tmp_path / "dropbox"

        entry = {"src": str(src_dir / "*.code-workspace"), "dest": str(dest_dir / "*.code-workspace")}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(entry)

        assert (dest_dir / "acme.code-workspace").read_text() == "acme"
        assert (dest_dir / "beta.code-workspace").read_text() == "beta"
        assert not (dest_dir / "notes.txt").exists()

    def test_pattern_in_parent_copies_files(self, hal_instance, tmp_path):
        src_dir = tmp_path / "projects"
        (src_dir / "acme").mkdir(parents=True)
        (src_dir / "acme" / "CLAUDE.local.md").write_text("acme")
        (src_dir / "beta").mkdir()

        dest_dir = tmp_path / "dropbox"
        entry = {"src": str(src_dir / "*" / "CLAUDE.local.md"), "dest": str(dest_dir / "*" / "CLAUDE.local.md")}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(entry)

        assert (dest_dir / "acme" / "CLAUDE.local.md").read_text() == "acme"
        assert not (dest_dir / "beta").exists()

    def test_pattern_in_parent_copies_directories(self, hal_instance, tmp_path):
        src_dir = tmp_path / "projects"
        (src_dir / "acme" / "tmp").mkdir(parents=True)
        (src_dir / "acme" / "tmp" / "notes.txt").write_text("notes")

        dest_dir = tmp_path / "dropbox"
        entry = {"src": str(src_dir / "*" / "tmp"), "dest": str(dest_dir / "*" / "tmp")}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(entry)

        assert (dest_dir / "acme" / "tmp" / "notes.txt").read_text() == "notes"

    def test_pattern_no_matches_is_noop(self, hal_instance, tmp_path):
        """A pattern that matches nothing copies nothing and does not create the dest."""
        src_dir = tmp_path / "projects"
        src_dir.mkdir()
        dest_dir = tmp_path / "dropbox"

        entry = {"src": str(src_dir / "*.code-workspace"), "dest": str(dest_dir / "*.code-workspace")}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(entry)

        assert not dest_dir.exists()

    def test_pattern_restore_reverses(self, hal_instance, tmp_path):
        """Swapping src/dest (as restore does) globs the dest side and writes back symmetrically."""
        backup_dir = tmp_path / "dropbox"
        backup_dir.mkdir()
        (backup_dir / "acme.code-workspace").write_text("backed up")

        local_dir = tmp_path / "projects"

        swapped = {"src": str(backup_dir / "*.code-workspace"), "dest": str(local_dir / "*.code-workspace")}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(swapped)

        assert (local_dir / "acme.code-workspace").read_text() == "backed up"


class TestCopyEntries:
    """_copy_entries copies every entry and re-raises the first failure only after the others have finished."""

    def test_failure_is_reraised_after_the_other_entries_ran(self, hal_instance):
        finished = []

        def copy_entry(entry):
            if entry["src"] == "fail":
                raise RuntimeError
            finished.append(entry["src"])

        hal_instance._copy_entry = copy_entry

        with pytest.raises(RuntimeError):
            hal_instance._copy_entries([{"src": "fail", "dest": "d"}, {"src": "ok", "dest": "d"}])

        assert finished == ["ok"]


class TestBackupRestore:
    """backup copies src->dest, restore copies dest->src after confirmation."""

    def test_backup_copies_entries(self, hal_instance, tmp_path):
        src = tmp_path / "live.txt"
        src.write_text("live data")
        dest = tmp_path / "dropbox" / "live.txt"

        entry = {"src": str(src), "dest": str(dest)}
        with (
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
        ):
            mock_dotfiles.data = {"backups": [entry]}
            hal_instance.backup(argparse.Namespace(prune=False, yes=False))

        assert dest.read_text() == "live data"

    def test_backup_preserves_dest_only_files(self, hal_instance, tmp_path):
        """Backup is additive: files already in the backup destination survive."""
        src = tmp_path / "live"
        src.mkdir()
        (src / "current.txt").write_text("current")

        dest = tmp_path / "dropbox"
        dest.mkdir()
        (dest / "deleted_long_ago.txt").write_text("keep me")

        entry = {"src": str(src), "dest": str(dest)}
        with (
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
        ):
            mock_dotfiles.data = {"backups": [entry]}
            hal_instance.backup(argparse.Namespace(prune=False, yes=False))

        assert (dest / "current.txt").read_text() == "current"
        assert (dest / "deleted_long_ago.txt").read_text() == "keep me"

    def test_restore_reverses_direction(self, hal_instance, tmp_path, monkeypatch):
        """Restore copies dest->src, creating missing parent directories."""
        backup_file = tmp_path / "dropbox" / "live.txt"
        backup_file.parent.mkdir()
        backup_file.write_text("backup data")
        local = tmp_path / "fresh" / "live.txt"

        entry = {"src": str(local), "dest": str(backup_file)}
        monkeypatch.setattr("builtins.input", lambda _: "y")
        with (
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
        ):
            mock_dotfiles.data = {"backups": [entry]}
            hal_instance.restore(argparse.Namespace())

        assert local.read_text() == "backup data"

    def test_restore_overwrites_existing_local(self, hal_instance, tmp_path, monkeypatch):
        backup_file = tmp_path / "dropbox" / "live.txt"
        backup_file.parent.mkdir()
        backup_file.write_text("backup data")
        local = tmp_path / "live.txt"
        local.write_text("corrupted")

        entry = {"src": str(local), "dest": str(backup_file)}
        monkeypatch.setattr("builtins.input", lambda _: "y")
        with (
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
        ):
            mock_dotfiles.data = {"backups": [entry]}
            hal_instance.restore(argparse.Namespace())

        assert local.read_text() == "backup data"

    def test_restore_aborts_without_confirmation(self, hal_instance, tmp_path, monkeypatch):
        backup_file = tmp_path / "dropbox" / "live.txt"
        backup_file.parent.mkdir()
        backup_file.write_text("backup data")
        local = tmp_path / "live.txt"
        local.write_text("untouched")

        entry = {"src": str(local), "dest": str(backup_file)}
        monkeypatch.setattr("builtins.input", lambda _: "")
        with (
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
        ):
            mock_dotfiles.data = {"backups": [entry]}
            hal_instance.restore(argparse.Namespace())

        assert local.read_text() == "untouched"

    def test_restore_aborts_on_eof(self, hal_instance, tmp_path, monkeypatch):
        """Non-interactive restore (no tty) defaults to abort."""
        backup_file = tmp_path / "dropbox" / "live.txt"
        backup_file.parent.mkdir()
        backup_file.write_text("backup data")
        local = tmp_path / "live.txt"
        local.write_text("untouched")

        def raise_eof(_prompt):
            raise EOFError

        entry = {"src": str(local), "dest": str(backup_file)}
        monkeypatch.setattr("builtins.input", raise_eof)
        with (
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
        ):
            mock_dotfiles.data = {"backups": [entry]}
            hal_instance.restore(argparse.Namespace())

        assert local.read_text() == "untouched"

    def test_sync_ignores_backups(self, hal_instance, tmp_path):
        """sync only processes links, never backup entries."""
        src = tmp_path / "live.txt"
        src.write_text("live data")
        dest = tmp_path / "dropbox" / "live.txt"

        entry = {"src": str(src), "dest": str(dest)}
        with (
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
        ):
            mock_dotfiles.data = {"links": [], "backups": [entry]}
            hal_instance.sync(argparse.Namespace())

        assert not dest.exists()

    def test_messages_abbreviate_the_home_directory(self, hal_instance, tmp_path, capsys):
        """A copy line names both paths, so a prefix-only abbreviation would shorten just the first."""
        home = tmp_path / "home"
        src = home / "live.txt"
        src.parent.mkdir()
        src.write_text("live data")
        dest = home / "dropbox" / "live.txt"

        with (
            patch("pathlib.Path.home", return_value=home),
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
        ):
            mock_dotfiles.data = {"backups": [{"src": str(src), "dest": str(dest)}]}
            hal_instance.backup(argparse.Namespace(prune=False, yes=False))

        out = capsys.readouterr().out
        assert "HAL: copy ~/live.txt -> ~/dropbox/live.txt" in out
        assert str(home) not in out

    def test_indents_continuation_lines_under_prefix(self, hal_instance, capsys):
        hal_instance._hal_says("copy a/ -> b/ (1 file)\n./x")

        assert capsys.readouterr().out == "HAL: copy a/ -> b/ (1 file)\n     ./x\n"


class TestBackupPrune:
    """--prune deletes files that exist only in the backup destination."""

    @staticmethod
    def _prune(hal_instance, entries, answer="y"):
        with (
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
            patch("builtins.input", return_value=answer),
        ):
            mock_dotfiles.data = {"backups": entries}
            hal_instance.backup(argparse.Namespace(prune=True, yes=False))

    def test_deletes_orphans_after_confirmation(self, hal_instance, tmp_path):
        src = tmp_path / "live"
        src.mkdir()
        (src / "current.txt").write_text("current")

        dest = tmp_path / "dropbox"
        dest.mkdir()
        (dest / "current.txt").write_text("current")
        (dest / "deleted_long_ago.txt").write_text("orphan")
        (dest / "gone").mkdir()
        (dest / "gone" / "nested.txt").write_text("orphan")

        self._prune(hal_instance, [{"src": str(src), "dest": str(dest)}])

        assert (dest / "current.txt").read_text() == "current"
        assert not (dest / "deleted_long_ago.txt").exists()
        assert not (dest / "gone").exists()

    def test_declining_keeps_everything(self, hal_instance, tmp_path):
        src = tmp_path / "live"
        src.mkdir()
        (src / "current.txt").write_text("current")

        dest = tmp_path / "dropbox"
        dest.mkdir()
        (dest / "orphan.txt").write_text("orphan")

        self._prune(hal_instance, [{"src": str(src), "dest": str(dest)}], answer="")

        assert (dest / "orphan.txt").read_text() == "orphan"

    def test_yes_skips_confirmation(self, hal_instance, tmp_path):
        """--yes deletes orphans without prompting."""
        src = tmp_path / "live"
        src.mkdir()

        dest = tmp_path / "dropbox"
        dest.mkdir()
        (dest / "orphan.txt").write_text("orphan")

        with (
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
            patch("builtins.input", side_effect=AssertionError("prompted")),
        ):
            mock_dotfiles.data = {"backups": [{"src": str(src), "dest": str(dest)}]}
            hal_instance.backup(argparse.Namespace(prune=True, yes=True))

        assert not (dest / "orphan.txt").exists()

    def test_backup_without_prune_deletes_nothing(self, hal_instance, tmp_path):
        src = tmp_path / "live"
        src.mkdir()
        (src / "current.txt").write_text("current")

        dest = tmp_path / "dropbox"
        dest.mkdir()
        (dest / "orphan.txt").write_text("orphan")

        with (
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
        ):
            mock_dotfiles.data = {"backups": [{"src": str(src), "dest": str(dest)}]}
            hal_instance.backup(argparse.Namespace(prune=False, yes=False))

        assert (dest / "orphan.txt").read_text() == "orphan"

    def test_missing_source_is_skipped(self, hal_instance, tmp_path):
        """A source that no longer exists must not turn its whole backup into orphans."""
        src = tmp_path / "unmounted"

        dest = tmp_path / "dropbox"
        dest.mkdir()
        (dest / "only_copy.txt").write_text("irreplaceable")

        self._prune(hal_instance, [{"src": str(src), "dest": str(dest)}])

        assert (dest / "only_copy.txt").read_text() == "irreplaceable"

    def test_emptied_source_prunes_its_backup(self, hal_instance, tmp_path):
        """A source emptied on purpose, down to only ignored files, still lists its backup's files as orphans."""
        src = tmp_path / "live"
        src.mkdir()
        (src / ".DS_Store").write_text("finder")

        dest = tmp_path / "dropbox"
        dest.mkdir()
        (dest / "deleted.txt").write_text("orphan")

        self._prune(hal_instance, [{"src": str(src), "dest": str(dest)}])

        assert not (dest / "deleted.txt").exists()

    def test_git_internals_are_never_pruned(self, hal_instance, tmp_path):
        """Objects git reclaimed locally stay in the backup instead of dominating the listing."""
        src = tmp_path / "live"
        (src / ".git" / "objects").mkdir(parents=True)
        (src / "README.md").write_text("readme")

        dest = tmp_path / "dropbox"
        (dest / ".git" / "objects").mkdir(parents=True)
        (dest / ".git" / "objects" / "stale").write_text("superseded")
        (dest / "README.md").write_text("readme")

        self._prune(hal_instance, [{"src": str(src), "dest": str(dest)}])

        assert (dest / ".git" / "objects" / "stale").read_text() == "superseded"

    def test_orphan_directory_holding_ignored_files_is_removed(self, hal_instance, tmp_path):
        """.DS_Store is filtered out of the diff, so rmdir would fail on a directory still holding one."""
        src = tmp_path / "live"
        src.mkdir()
        (src / "current.txt").write_text("current")

        dest = tmp_path / "dropbox"
        dest.mkdir()
        (dest / "current.txt").write_text("current")
        (dest / "gone").mkdir()
        (dest / "gone" / ".DS_Store").write_text("finder")
        (dest / "gone" / "cached").mkdir()
        (dest / "gone" / "cached" / "__pycache__").mkdir()

        self._prune(hal_instance, [{"src": str(src), "dest": str(dest)}])

        assert not (dest / "gone").exists()

    def test_orphan_directory_holding_git_is_removed(self, hal_instance, tmp_path):
        """.git is copied but filtered out of the diff, so rmdir would fail on a removed worktree's backup."""
        src = tmp_path / "live"
        (src / "worktree").mkdir(parents=True)
        (src / "worktree" / ".git").write_text("gitdir: /elsewhere/.git/worktrees/worktree")
        (src / "worktree" / "README.md").write_text("readme")
        dest = tmp_path / "dropbox"

        with (
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
        ):
            mock_dotfiles.data = {"backups": [{"src": str(src), "dest": str(dest)}]}
            hal_instance.backup(argparse.Namespace(prune=False, yes=False))
        assert (dest / "worktree" / ".git").is_file()

        shutil.rmtree(src / "worktree")
        self._prune(hal_instance, [{"src": str(src), "dest": str(dest)}])

        assert not (dest / "worktree").exists()

    def test_opted_out_entry_reports_its_expanded_destination(self, hal_instance, tmp_path, capsys):
        """The manifest stores a {{HOME}} template, which is not a path the reader can act on."""
        src = tmp_path / "live"
        src.mkdir()
        (src / "current.txt").write_text("current")

        dest = tmp_path / "dropbox"
        dest.mkdir()
        (dest / "archived.txt").write_text("only copy left")

        # Real _expand_template, so the template is genuinely expanded; only its
        # under-home guard is neutralised, since tmp_path is outside both allowed roots
        with (
            patch.object(hal_instance, "_validate_path"),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
            patch("builtins.input", return_value=""),
        ):
            mock_dotfiles.data = {"backups": [{"src": "{{HOME}}/hal-prune-test-absent", "dest": str(dest), "prune": False}]}
            hal_instance.backup(argparse.Namespace(prune=True, yes=False))

        assert f"prune disabled {dest}" in capsys.readouterr().out

    def test_entry_can_opt_out_of_pruning(self, hal_instance, tmp_path):
        """A backup whose destination outlives its source keeps its orphans."""
        src = tmp_path / "live"
        src.mkdir()
        (src / "current.txt").write_text("current")

        dest = tmp_path / "dropbox"
        dest.mkdir()
        (dest / "archived.txt").write_text("only copy left")

        self._prune(hal_instance, [{"src": str(src), "dest": str(dest), "prune": False}], answer="y")

        assert (dest / "archived.txt").read_text() == "only copy left"

    def test_opting_one_entry_out_leaves_the_others(self, hal_instance, tmp_path):
        kept_src = tmp_path / "kept_live"
        kept_src.mkdir()
        (kept_src / "current.txt").write_text("current")
        kept_dest = tmp_path / "kept_dropbox"
        kept_dest.mkdir()
        (kept_dest / "archived.txt").write_text("only copy left")

        pruned_src = tmp_path / "pruned_live"
        pruned_src.mkdir()
        (pruned_src / "current.txt").write_text("current")
        pruned_dest = tmp_path / "pruned_dropbox"
        pruned_dest.mkdir()
        (pruned_dest / "orphan.txt").write_text("orphan")

        entries = [
            {"src": str(kept_src), "dest": str(kept_dest), "prune": False},
            {"src": str(pruned_src), "dest": str(pruned_dest)},
        ]
        self._prune(hal_instance, entries)

        assert (kept_dest / "archived.txt").read_text() == "only copy left"
        assert not (pruned_dest / "orphan.txt").exists()

    def test_orphan_under_overlapping_entries_is_listed_and_removed_once(self, hal_instance, tmp_path, capsys):
        src = tmp_path / "live"
        (src / "tmp").mkdir(parents=True)
        (src / "tmp" / "current.txt").write_text("current")

        dest = tmp_path / "dropbox"
        (dest / "tmp").mkdir(parents=True)
        (dest / "tmp" / "current.txt").write_text("current")
        (dest / "tmp" / "orphan.txt").write_text("orphan")

        entries = [
            {"src": str(src), "dest": str(dest)},
            {"src": str(src / "tmp"), "dest": str(dest / "tmp")},
        ]
        self._prune(hal_instance, entries)

        assert "1 orphan in backup" in capsys.readouterr().out
        assert not (dest / "tmp" / "orphan.txt").exists()

    def test_prune_true_is_the_same_as_omitting_it(self, hal_instance, tmp_path):
        src = tmp_path / "live"
        src.mkdir()
        (src / "current.txt").write_text("current")

        dest = tmp_path / "dropbox"
        dest.mkdir()
        (dest / "orphan.txt").write_text("orphan")

        self._prune(hal_instance, [{"src": str(src), "dest": str(dest), "prune": True}])

        assert not (dest / "orphan.txt").exists()

    def test_symlinked_source_directory_is_followed(self, hal_instance, tmp_path):
        """copytree dereferences source symlinks, so the backup holds real files that must not read as orphans."""
        src = tmp_path / "live"
        (src / "real" / "skill").mkdir(parents=True)
        (src / "real" / "skill" / "SKILL.md").write_text("skill")
        (src / "linked").symlink_to(src / "real")

        dest = tmp_path / "dropbox"
        (dest / "real" / "skill").mkdir(parents=True)
        (dest / "real" / "skill" / "SKILL.md").write_text("skill")
        (dest / "linked" / "skill").mkdir(parents=True)
        (dest / "linked" / "skill" / "SKILL.md").write_text("skill")

        self._prune(hal_instance, [{"src": str(src), "dest": str(dest)}])

        assert (dest / "linked" / "skill" / "SKILL.md").read_text() == "skill"

    def test_file_deleted_behind_a_symlinked_source_directory_is_an_orphan(self, hal_instance, tmp_path):
        """Following the symlink must still surface what was deleted on the other side of it."""
        src = tmp_path / "live"
        (src / "real").mkdir(parents=True)
        (src / "real" / "kept.md").write_text("kept")
        (src / "linked").symlink_to(src / "real")

        dest = tmp_path / "dropbox"
        (dest / "real").mkdir(parents=True)
        (dest / "real" / "kept.md").write_text("kept")
        (dest / "linked").mkdir()
        (dest / "linked" / "kept.md").write_text("kept")
        (dest / "linked" / "removed.md").write_text("orphan")

        self._prune(hal_instance, [{"src": str(src), "dest": str(dest)}])

        assert (dest / "linked" / "kept.md").read_text() == "kept"
        assert not (dest / "linked" / "removed.md").exists()

    def test_symlink_loop_in_source_terminates(self, hal_instance, tmp_path):
        """A source symlink pointing at its own ancestor must not walk forever.

        Diffing only, not through backup(): shutil.copytree follows the loop until the
        filesystem stops it, so a source shaped like this breaks `hal backup` on its own.
        """
        src = tmp_path / "live"
        (src / "nested").mkdir(parents=True)
        (src / "nested" / "current.txt").write_text("current")
        (src / "nested" / "loop").symlink_to(src)

        dest = tmp_path / "dropbox"
        (dest / "nested").mkdir(parents=True)
        (dest / "nested" / "current.txt").write_text("current")
        (dest / "orphan.txt").write_text("orphan")

        entry = {"src": str(src), "dest": str(dest)}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            orphans = hal_instance._find_orphans(entry)

        assert orphans == [dest / "orphan.txt"]

    def test_symlinked_destination_directory_is_not_followed(self, hal_instance, tmp_path):
        """Descending a destination symlink would delete through it, outside the backup."""
        src = tmp_path / "live"
        src.mkdir()
        (src / "current.txt").write_text("current")

        outside = tmp_path / "outside"
        outside.mkdir()
        (outside / "unrelated.txt").write_text("not part of any backup")

        dest = tmp_path / "dropbox"
        dest.mkdir()
        (dest / "current.txt").write_text("current")
        (dest / "link").symlink_to(outside)

        self._prune(hal_instance, [{"src": str(src), "dest": str(dest)}])

        assert not (dest / "link").exists()
        assert (outside / "unrelated.txt").read_text() == "not part of any backup"

    def test_undeletable_directory_is_kept_and_prune_continues(self, hal_instance, tmp_path):
        """A directory holding something the listing never accounted for survives intact, and later orphans still go."""
        src = tmp_path / "live"
        (src / "current").mkdir(parents=True)

        dest = tmp_path / "dropbox"
        (dest / "current").mkdir(parents=True)
        (dest / "abandoned_repo" / ".git").mkdir(parents=True)
        (dest / "aa_orphan.txt").write_text("orphan")

        # A sync client writes into the orphan directory while the prompt is open, after the listing was taken
        def confirm_while_syncing(_question):
            (dest / "abandoned_repo" / "synced.txt").write_text("unlisted")
            return "y"

        with (
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
            patch("builtins.input", side_effect=confirm_while_syncing),
        ):
            mock_dotfiles.data = {"backups": [{"src": str(src / "*"), "dest": str(dest / "*")}]}
            hal_instance.backup(argparse.Namespace(prune=True, yes=False))

        assert (dest / "abandoned_repo" / ".git").is_dir()
        assert (dest / "abandoned_repo" / "synced.txt").read_text() == "unlisted"
        assert not (dest / "aa_orphan.txt").exists()

    def test_symlink_orphan_is_unlinked_without_touching_target(self, hal_instance, tmp_path):
        src = tmp_path / "live"
        src.mkdir()
        (src / "current.txt").write_text("current")

        target = tmp_path / "target"
        target.mkdir()
        (target / "keep.txt").write_text("keep")

        dest = tmp_path / "dropbox"
        dest.mkdir()
        (dest / "current.txt").write_text("current")
        (dest / "link").symlink_to(target)

        self._prune(hal_instance, [{"src": str(src), "dest": str(dest)}])

        assert not (dest / "link").exists()
        assert (target / "keep.txt").read_text() == "keep"

    def test_glob_entry_unlinks_symlink_orphan_without_touching_target(self, hal_instance, tmp_path, capsys):
        """Listing what an unmatched symlink points at would delete it, outside the backup."""
        src = tmp_path / "live"
        (src / "current").mkdir(parents=True)

        target = tmp_path / "target"
        target.mkdir()
        (target / "keep.txt").write_text("keep")

        dest = tmp_path / "dropbox"
        (dest / "current").mkdir(parents=True)
        (dest / "link").symlink_to(target)

        self._prune(hal_instance, [{"src": str(src / "*"), "dest": str(dest / "*")}])

        assert "1 orphan in backup" in capsys.readouterr().out
        assert not (dest / "link").is_symlink()
        assert (target / "keep.txt").read_text() == "keep"

    def test_glob_entry_prunes_unmatched_files(self, hal_instance, tmp_path):
        src_dir = tmp_path / "projects"
        src_dir.mkdir()
        (src_dir / "acme.code-workspace").write_text("acme")

        dest_dir = tmp_path / "dropbox"
        dest_dir.mkdir()
        (dest_dir / "acme.code-workspace").write_text("acme")
        (dest_dir / "renamed.code-workspace").write_text("orphan")
        (dest_dir / "notes.txt").write_text("not covered by the pattern")

        entry = {"src": str(src_dir / "*.code-workspace"), "dest": str(dest_dir / "*.code-workspace")}
        self._prune(hal_instance, [entry])

        assert (dest_dir / "acme.code-workspace").read_text() == "acme"
        assert not (dest_dir / "renamed.code-workspace").exists()
        assert (dest_dir / "notes.txt").exists()

    def test_glob_entry_with_no_source_matches_is_skipped(self, hal_instance, tmp_path):
        src_dir = tmp_path / "projects"
        src_dir.mkdir()

        dest_dir = tmp_path / "dropbox"
        dest_dir.mkdir()
        (dest_dir / "only_copy.code-workspace").write_text("irreplaceable")

        entry = {"src": str(src_dir / "*.code-workspace"), "dest": str(dest_dir / "*.code-workspace")}
        self._prune(hal_instance, [entry])

        assert (dest_dir / "only_copy.code-workspace").read_text() == "irreplaceable"

    def test_glob_in_parent_prunes_unmatched_directories(self, hal_instance, tmp_path):
        src_dir = tmp_path / "projects"
        (src_dir / "acme" / "tmp").mkdir(parents=True)

        dest_dir = tmp_path / "dropbox"
        (dest_dir / "acme" / "tmp").mkdir(parents=True)
        (dest_dir / "retired" / "tmp").mkdir(parents=True)

        entry = {"src": str(src_dir / "*" / "tmp"), "dest": str(dest_dir / "*" / "tmp")}
        self._prune(hal_instance, [entry])

        assert (dest_dir / "acme" / "tmp").is_dir()
        assert not (dest_dir / "retired" / "tmp").exists()

    def test_glob_in_parent_lists_and_prunes_files_inside_unmatched_directories(self, hal_instance, tmp_path, capsys):
        src_dir = tmp_path / "projects"
        (src_dir / "acme" / "local").mkdir(parents=True)
        (src_dir / "acme" / "local" / "kept.md").write_text("kept")
        (src_dir / "retired").mkdir()

        dest_dir = tmp_path / "dropbox"
        (dest_dir / "acme" / "local").mkdir(parents=True)
        (dest_dir / "acme" / "local" / "kept.md").write_text("kept")
        (dest_dir / "retired" / "local" / "drafts").mkdir(parents=True)
        (dest_dir / "retired" / "local" / "notes.md").write_text("orphan")
        (dest_dir / "retired" / "local" / "drafts" / "plan.md").write_text("orphan")

        entry = {"src": str(src_dir / "*" / "local"), "dest": str(dest_dir / "*" / "local")}
        self._prune(hal_instance, [entry])

        out = capsys.readouterr().out
        assert "4 orphans in backup" in out
        assert f"  {dest_dir / 'retired' / 'local' / 'notes.md'}\n" in out
        assert f"  {dest_dir / 'retired' / 'local' / 'drafts' / 'plan.md'}\n" in out
        assert "pruned 4" in out
        assert not (dest_dir / "retired" / "local").exists()
        assert (dest_dir / "acme" / "local" / "kept.md").read_text() == "kept"

    def test_glob_in_parent_prunes_files_inside_matched_directories(self, hal_instance, tmp_path):
        src_dir = tmp_path / "projects"
        (src_dir / "acme" / "tmp").mkdir(parents=True)
        (src_dir / "acme" / "tmp" / "kept.md").write_text("kept")

        dest_dir = tmp_path / "dropbox"
        (dest_dir / "acme" / "tmp").mkdir(parents=True)
        (dest_dir / "acme" / "tmp" / "kept.md").write_text("kept")
        (dest_dir / "acme" / "tmp" / "deleted.md").write_text("orphan")

        entry = {"src": str(src_dir / "*" / "tmp"), "dest": str(dest_dir / "*" / "tmp")}
        self._prune(hal_instance, [entry])

        assert (dest_dir / "acme" / "tmp" / "kept.md").read_text() == "kept"
        assert not (dest_dir / "acme" / "tmp" / "deleted.md").exists()

    def test_glob_entry_with_renaming_pattern_keeps_what_it_just_copied(self, hal_instance, tmp_path):
        """Copying splices the star into dest, so pruning must expect the spliced name, not the source name."""
        src_dir = tmp_path / "projects"
        src_dir.mkdir()
        (src_dir / "foo-1.log").write_text("one")

        dest_dir = tmp_path / "dropbox"
        dest_dir.mkdir()

        entry = {"src": str(src_dir / "foo-*.log"), "dest": str(dest_dir / "bar-*.log")}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(entry)
            orphans = hal_instance._find_orphans(entry)

        assert (dest_dir / "bar-1.log").read_text() == "one"
        assert orphans == []

    def test_glob_entry_with_renaming_pattern_still_reports_unmatched_files(self, hal_instance, tmp_path):
        """A dest file whose star segment no longer has a source match is an orphan under a renaming pair."""
        src_dir = tmp_path / "projects"
        src_dir.mkdir()
        (src_dir / "foo-1.log").write_text("one")

        dest_dir = tmp_path / "dropbox"
        dest_dir.mkdir()
        (dest_dir / "bar-9.log").write_text("orphan")

        entry = {"src": str(src_dir / "foo-*.log"), "dest": str(dest_dir / "bar-*.log")}
        with patch.object(hal_instance, "_expand_template", side_effect=Path):
            hal_instance._copy_entry(entry)
            orphans = hal_instance._find_orphans(entry)

        assert orphans == [dest_dir / "bar-9.log"]

    def test_no_orphans_skips_the_prompt(self, hal_instance, tmp_path):
        src = tmp_path / "live"
        src.mkdir()
        (src / "current.txt").write_text("current")

        dest = tmp_path / "dropbox"
        dest.mkdir()

        def fail_if_called(_prompt):
            pytest.fail("prompted with nothing to prune")

        with (
            patch.object(hal_instance, "_expand_template", side_effect=Path),
            patch.object(hal_instance, "dotfiles") as mock_dotfiles,
            patch("builtins.input", side_effect=fail_if_called),
        ):
            mock_dotfiles.data = {"backups": [{"src": str(src), "dest": str(dest)}]}
            hal_instance.backup(argparse.Namespace(prune=True, yes=False))

    def test_listing_precedes_the_prompt(self, hal_instance, tmp_path, capsys):
        src = tmp_path / "live"
        src.mkdir()
        (src / "current.txt").write_text("current")

        dest = tmp_path / "dropbox"
        dest.mkdir()
        (dest / "orphan.txt").write_text("orphan")

        self._prune(hal_instance, [{"src": str(src), "dest": str(dest)}], answer="")

        out = capsys.readouterr().out
        assert "1 orphan in backup, absent from source:" in out
        assert str(dest / "orphan.txt") in out


class TestArgParsing:
    def test_unknown_args_rejected_for_link(self, hal_module):
        """Non-update commands should reject unknown arguments."""
        sys.argv = ["hal", "link", "--bogus", "somefile"]
        hal = hal_module.HAL9000()
        with pytest.raises(SystemExit) as exc_info:
            hal.read_lips()
        assert exc_info.value.code == 2

    def test_unknown_args_rejected_for_sync(self, hal_module):
        """sync should also reject unknown arguments."""
        sys.argv = ["hal", "sync", "--unknown"]
        hal = hal_module.HAL9000()
        with pytest.raises(SystemExit) as exc_info:
            hal.read_lips()
        assert exc_info.value.code == 2

    def test_prune_rejected_for_restore(self, hal_module):
        """--prune belongs to backup only; restore must not silently accept it."""
        sys.argv = ["hal", "restore", "--prune"]
        hal = hal_module.HAL9000()
        with pytest.raises(SystemExit) as exc_info:
            hal.read_lips()
        assert exc_info.value.code == 2

    def test_unknown_args_without_subcommand_rejected(self, hal_module, monkeypatch):
        """A bare unknown flag gets the usage error, not a traceback from the missing func default."""
        monkeypatch.setattr(sys, "argv", ["hal", "--bogus"])
        hal = hal_module.HAL9000()
        with pytest.raises(SystemExit) as exc_info:
            hal.read_lips()
        assert exc_info.value.code == 2

    def test_unknown_args_pass_through_for_update(self, hal_module, monkeypatch):
        """update forwards unrecognized arguments instead of rejecting them."""
        forwarded = []
        monkeypatch.setattr(hal_module.HAL9000, "update", lambda _self, namespace: forwarded.append(namespace.extra_args))
        monkeypatch.setattr(sys, "argv", ["hal", "update", "--tags", "python"])

        hal_module.HAL9000().read_lips()

        assert forwarded == [["--tags", "python"]]


class TestPathRefusal:
    """PathNotAllowedError raised anywhere below dispatch becomes the refusal line and exit code 1."""

    def test_unsafe_filename_exits_1_with_the_refusal(self, hal_module, monkeypatch, capsys):
        monkeypatch.setattr(sys, "argv", ["hal", "link", "/etc/passwd"])

        with pytest.raises(SystemExit) as exc_info:
            hal_module.HAL9000().read_lips()

        assert exc_info.value.code == 1
        assert "I'm sorry, Dave. I'm afraid I can't do that:" in capsys.readouterr().out

    def test_unsafe_manifest_entry_exits_1_after_the_other_entries_finish(self, hal_module, tmp_path, monkeypatch, capsys):
        (tmp_path / "ok.txt").write_text("ok")
        manifest = tmp_path / "hal_dotfiles.json"
        entries = {"backups": [{"src": "{{HOME}}/ok.txt", "dest": "{{HOME}}/ok.bak"}, {"src": "{{HOME}}/ok.txt", "dest": "/etc/hal-test"}], "links": []}
        manifest.write_text(json.dumps(entries))
        monkeypatch.setattr(Path, "home", lambda: tmp_path)
        monkeypatch.setattr(hal_module.Dotfiles, "DEFAULT_CONFIG", manifest)
        monkeypatch.setattr(sys, "argv", ["hal", "backup"])

        with pytest.raises(SystemExit) as exc_info:
            hal_module.HAL9000().read_lips()

        assert exc_info.value.code == 1
        assert (tmp_path / "ok.bak").read_text() == "ok"
        assert "I'm sorry, Dave. I'm afraid I can't do that:" in capsys.readouterr().out
