output "public_ip" {
  value = aws_eip.web.public_ip
}

output "ssh_command" {
  value = "ssh -i ~/.ssh/careops_ec2 ubuntu@${aws_eip.web.public_ip}"
}