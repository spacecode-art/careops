output "public_ip" {
  value = aws_eip.web.public_ip
}

output "ssh_command" {
  value = "ssh -i ~/.ssh/careops_ec2 ubuntu@${aws_eip.web.public_ip}"
}
output "artifacts_bucket" {
  value = aws_s3_bucket.artifacts.id
}

output "instance_id" {
  value = aws_instance.web.id
}

output "ci_role_arn" {
  value = aws_iam_role.ci.arn
}