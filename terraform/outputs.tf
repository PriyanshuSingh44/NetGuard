output "server_public_ip" {
  description = "Public IP address of the Ubuntu server (add this to ansible/inventory.ini)"
  value       = aws_instance.netguard_server.public_ip
}

output "dashboard_url" {
  description = "URL for the NetGuard web dashboard"
  value       = "http://${aws_instance.netguard_server.public_ip}:5000"
}

output "nagios_url" {
  description = "URL for the Nagios Core web interface"
  value       = "http://${aws_instance.netguard_server.public_ip}/nagios/"
}

