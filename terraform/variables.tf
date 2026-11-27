variable "aws_region" {
  description = "AWS region where the Ubuntu server will be created"
  type        = string
  default     = "ap-south-1"
}

variable "instance_type" {
  description = "EC2 instance type (t3.micro / t2.micro are Free Tier eligible)"
  type        = string
  default     = "t3.micro"
}

variable "key_name" {
  description = "Name of your existing AWS EC2 SSH key pair (do not commit .pem files)"
  type        = string
}

variable "allowed_ssh_cidr" {
  description = "CIDR block allowed to SSH (replace with your_ip/32 for better security)"
  type        = string
  default     = "0.0.0.0/0"
}

