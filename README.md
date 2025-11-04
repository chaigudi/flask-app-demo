**Flask Application on Amazon EKS with AWS Secrets Manager and ALB Ingress**

This project demonstrates how to securely deploy a Flask web application on Amazon EKS using a private ECR image, AWS Secrets Manager for credential management and an Application Load Balancer ingress for external access.

It integrates multiple AWS and Kubernetes components into a complete, production grade workflow.


**Architecture Overview**

**Flask App** : A simple Python app retrieving secrets dynamically from AWS Secrets Manager.

**Docker + ECR** : Containerized the app and pushed it to Amazon Ecr.

**EKS Cluster** : Kubernetes cluster running the application pods.

**IRSA** : Grants access to Secrets Manager from within pods.

**AWS Load Balancer Controller** : Manages ALB creation and routing for Ingress resources.


**Step-by-Step Setup**

1️. **Create EKS Cluster & Node Group**
aws eks create-cluster \
  --name flask-demo-cluster \
  --role-arn arn:aws:iam::850307060667:role/EKSClusterRole \
  --resources-vpc-config subnetIds=subnet-00aeb7e8d31941124,subnet-0d10f145b0c323a2c \
  --region ap-south-1

aws eks create-nodegroup \
  --cluster-name flask-demo-cluster \
  --nodegroup-name flask-demo-nodegroup \
  --node-role arn:aws:iam::850307060667:role/EKSNodeRole \
  --subnets subnet-00aeb7e8d31941124 subnet-0d10f145b0c323a2c \
  --scaling-config minSize=1,maxSize=2,desiredSize=1 \
  --ami-type AL2023_x86_64_STANDARD \
  --instance-types t3.small \
  --disk-size 20 \
  --region ap-south-1

2️. **Configure IAM Roles for Service Account IRSA**

Get OIDC provider for your cluster:

aws eks describe-cluster \
  --name flask-demo-cluster \
  --region ap-south-1 \
  --query "cluster.identity.oidc.issuer" \
  --output text


Create IAM role and policies for Secrets Manager:

aws iam create-role \
  --role-name IRSASecretsRole \
  --assume-role-policy-document file://irsa-trust-policy.json

aws iam put-role-policy \
  --role-name IRSASecretsRole \
  --policy-name SecretsManagerAccessPolicy \
  --policy-document file://irsa-secrets-policy.json

3️. **Install AWS Load Balancer Controller**

Create IAM policy for controller:

aws iam create-policy \
  --policy-name AWSLoadBalancerControllerIAMPolicy \
  --policy-document file://iam-policy.json


Create IAM service account using eksctl:

eksctl create iamserviceaccount \
  --cluster=flask-demo-cluster \
  --namespace=kube-system \
  --name=aws-load-balancer-controller \
  --attach-policy-arn=arn:aws:iam::850307060667:policy/AWSLoadBalancerControllerIAMPolicy \
  --approve \
  --region=ap-south-1


Install controller with Helm:

helm install aws-load-balancer-controller eks/aws-load-balancer-controller \
  -n kube-system \
  --set clusterName=flask-demo-cluster \
  --set serviceAccount.create=false \
  --set serviceAccount.name=aws-load-balancer-controller \
  --set region=ap-south-1 \
  --set vpcId=vpc-0cdeb2b5509d868e1

4️. **Build and Push Flask Docker Image**
docker build -t flask-demo .
docker tag flask-demo:latest 850307060667.dkr.ecr.ap-south-1.amazonaws.com/flask-demo:latest
docker push 850307060667.dkr.ecr.ap-south-1.amazonaws.com/flask-demo:latest

5️. **Deploy Flask App to EKS**
Apply the manifests:

kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl apply -f ingress.yaml

6️. **Store and Update Secrets in AWS Secrets Manager**
aws secretsmanager update-secret \
  --secret-id flask/db \
  --secret-string '{"username":"admin","password":"Passw0rd123"}' \
  --region ap-south-1

Check pod connectivity and logs:

kubectl get pods
kubectl logs flask-demo-859d76474d-mr4pq


Exec inside pod and verify secret access:

kubectl exec -it kubectl logs flask-demo-859d76474d-mr4pq -- python -c "import boto3; print(boto3.client('sts').get_caller_identity())"


Access your app via ALB DNS:
http://k8s-default-flasking-4dd128d1e7-1849961902.ap-south-1.elb.amazonaws.com/

You should see:

Flask App Working!
Username: admin
Password: Passw0rd123
