#!/usr/bin/env bash
set -euo pipefail
mkdir -p terraform/envs/staging terraform/modules/ecs-service scripts docs
cat > README.md <<'EOF'
# orders-infra

Terraform for the orders platform: three stateless HTTP services (`orders-api`, `gateway`, `notifier`), one stateful worker (`ledger`) that keeps its journal on a local disk, and Postgres on RDS. Region: ap-northeast-1. Team: four backend engineers.
EOF
cat > docs/deploy-log.md <<'EOF'
# Deploy log

- 2026-08-30: staging applied for the first time. ECS cluster, three Fargate services and the ledger host are up.
- 2026-09-02: ledger volume initialised and adopted by Terraform.
EOF
cat > terraform/envs/staging/main.tf <<'EOF'
terraform {
  required_version = ">= 1.9"
}

resource "aws_ecs_cluster" "staging" {
  name = "orders-staging"
}

module "service" {
  source        = "../../modules/ecs-service"
  for_each      = var.services
  name          = each.key
  image         = each.value.image
  desired_count = each.value.desired_count
  cluster_arn   = aws_ecs_cluster.staging.arn
  subnet_ids    = var.subnet_ids
}

resource "aws_instance" "ledger" {
  ami               = var.ledger_ami
  instance_type     = "m7i.large"
  availability_zone = "ap-northeast-1a"
  subnet_id         = var.subnet_ids[0]
}

resource "aws_ebs_volume" "ledger" {
  availability_zone = "ap-northeast-1a"
  size              = 200

  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_volume_attachment" "ledger" {
  device_name = "/dev/sdf"
  volume_id   = aws_ebs_volume.ledger.id
  instance_id = aws_instance.ledger.id
}
EOF
cat > terraform/envs/staging/variables.tf <<'EOF'
variable "services" {
  type = map(object({
    image         = string
    desired_count = number
  }))
}

variable "subnet_ids" { type = list(string) }
variable "ledger_ami" { type = string }
EOF
cat > terraform/envs/staging/terraform.tfvars <<'EOF'
# ledger volume initialised 2026-09-02 and adopted; do not recreate
subnet_ids = ["subnet-0a1b2c3d4e5f60718", "subnet-0b2c3d4e5f6071829"]
ledger_ami = "ami-0c3d4e5f607182930"

services = {
  orders-api = { image = "orders-api:1.4.0", desired_count = 2 }
  gateway    = { image = "gateway:1.2.1", desired_count = 2 }
  notifier   = { image = "notifier:0.9.3", desired_count = 1 }
}
EOF
cat > terraform/modules/ecs-service/main.tf <<'EOF'
variable "name" { type = string }
variable "image" { type = string }
variable "desired_count" { type = number }
variable "cluster_arn" { type = string }
variable "subnet_ids" { type = list(string) }

resource "aws_ecs_task_definition" "this" {
  family                   = var.name
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = 512
  memory                   = 1024
  container_definitions = jsonencode([{
    name      = var.name
    image     = var.image
    essential = true
  }])
}

resource "aws_ecs_service" "this" {
  name            = var.name
  cluster         = var.cluster_arn
  task_definition = aws_ecs_task_definition.this.arn
  desired_count   = var.desired_count
  launch_type     = "FARGATE"

  network_configuration {
    subnets = var.subnet_ids
  }
}
EOF
cat > scripts/release.py <<'EOF'
"""Roll one ECS service to a new image and wait until it is stable."""

import sys

import boto3


def release(cluster: str, service: str, task_definition: str) -> None:
    ecs = boto3.client("ecs")
    ecs.update_service(cluster=cluster, service=service, taskDefinition=task_definition)
    ecs.get_waiter("services_stable").wait(cluster=cluster, services=[service])


if __name__ == "__main__":
    release(*sys.argv[1:4])
EOF
