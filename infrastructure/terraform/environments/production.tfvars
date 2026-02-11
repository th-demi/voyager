environment = "production"
aws_region  = "us-east-1"

vpc_cidr             = "10.0.0.0/16"
availability_zones   = ["us-east-1a", "us-east-1b", "us-east-1c"]
private_subnet_cidrs = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
public_subnet_cidrs  = ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"]

domain_name = "voyager.travel"

# Database - production sizing
db_instance_class        = "db.t3.small"
db_allocated_storage     = 50
db_max_allocated_storage = 500

# Redis - production sizing
redis_node_type = "cache.t3.small"

# ECS - production sizing
backend_cpu           = "1024"
backend_memory        = "2048"
backend_desired_count = 3
backend_min_count     = 2
backend_max_count     = 20