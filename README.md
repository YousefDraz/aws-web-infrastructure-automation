# AWS Web Infrastructure Automation

Automate the deployment of a highly available web infrastructure on AWS using **Python** and **Boto3**.

This project automatically creates and configures a complete AWS web infrastructure including networking, load balancing, auto scaling, and a MySQL database.

---

## 🏗️ Architecture

The infrastructure is deployed inside a custom Amazon VPC across two Availability Zones.

![AWS Architecture](docs/architecture.png)

### Architecture Overview

The infrastructure consists of:

* Custom Amazon VPC
* Two Public Subnets
* Two Private Subnets
* Internet Gateway
* NAT Gateway
* Public and Private Route Tables
* Application Load Balancer
* Target Group
* EC2 Launch Template
* Auto Scaling Group
* Amazon RDS MySQL
* Separate Security Groups

The EC2 web servers and RDS database are deployed in private subnets, while the Application Load Balancer is deployed in the public subnets.

---

## 🔄 How It Works

```text
Internet
   │
   ▼
Internet Gateway
   │
   ▼
Application Load Balancer
   │
   │ HTTP : 80
   ▼
Auto Scaling Group
   │
   ├── EC2 Web Server
   │
   └── EC2 Web Server
          │
          │ MySQL : 3306
          ▼
      Amazon RDS
         MySQL
```

### Traffic Flow

1. Users send HTTP requests to the Application Load Balancer.
2. The ALB listens on port `80`.
3. The ALB forwards requests to the EC2 instances through the Target Group.
4. EC2 instances run inside private subnets.
5. The NAT Gateway provides outbound internet access for resources in the private subnets.
6. The web servers communicate with the RDS MySQL database through port `3306`.
7. Security Groups control communication between the ALB, EC2 instances, and RDS.

---

## ☁️ AWS Services Used

| AWS Service               | Purpose                                                |
| ------------------------- | ------------------------------------------------------ |
| Amazon VPC                | Provides the isolated network environment              |
| Amazon EC2                | Runs the web servers                                   |
| Application Load Balancer | Distributes incoming HTTP traffic                      |
| Auto Scaling Group        | Maintains and scales EC2 instances                     |
| NAT Gateway               | Provides outbound internet access from private subnets |
| Internet Gateway          | Provides internet access to public subnets             |
| Amazon RDS                | Hosts the MySQL database                               |
| Security Groups           | Controls network traffic                               |
| Target Group              | Registers EC2 instances behind the ALB                 |
| Route Tables              | Controls network routing                               |

---

## ✨ Features

* Automated AWS infrastructure deployment using Python.
* Custom VPC creation.
* Two public subnets across two Availability Zones.
* Two private subnets across two Availability Zones.
* Internet Gateway configuration.
* NAT Gateway configuration.
* Public and private route tables.
* Internet-facing Application Load Balancer.
* HTTP listener on port `80`.
* Target Group with HTTP health checks.
* EC2 Launch Template.
* Auto Scaling Group.
* Minimum of 2 EC2 instances.
* Desired capacity of 2 instances.
* Maximum of 4 instances.
* Amazon RDS MySQL database.
* Multi-AZ RDS configuration.
* Separate Security Groups for ALB, web servers, and database.
* EC2 User Data automation.

---

## 📁 Project Structure

```text
aws_web_automation/
│
├── .gitignore
├── README.md
├── config.py
├── main.py
├── requirements.txt
├── user_data_script.txt
│
└── docs/
    ├── architecture.png
    ├── deployment-output.png
    ├── load-balancer.png
    ├── auto-scaling.png
    └── rds.png
```

### Main Files

**`main.py`**

Contains the main automation logic responsible for creating the AWS infrastructure using Boto3.

**`config.py`**

Contains configuration values such as:

* AWS Region
* VPC CIDR
* Public subnet CIDRs
* Private subnet CIDRs
* Availability Zones
* EC2 instance type
* AMI ID

**`user_data_script.txt`**

Contains the EC2 User Data script used by instances launched through the Auto Scaling Group.

**`requirements.txt`**

Contains the Python dependencies required by the project.

---

## ⚙️ Deployment Process

The Python script creates the infrastructure in the following order:

1. Create VPC.
2. Create two public subnets.
3. Enable automatic public IP assignment.
4. Create two private subnets.
5. Create and attach an Internet Gateway.
6. Create the public route table.
7. Add the default route through the Internet Gateway.
8. Allocate an Elastic IP.
9. Create a NAT Gateway.
10. Wait for the NAT Gateway to become available.
11. Create the private route table.
12. Add the default route through the NAT Gateway.
13. Create the Web Security Group.
14. Load the EC2 User Data script.
15. Create the Target Group.
16. Create the ALB Security Group.
17. Configure ALB-to-EC2 communication.
18. Create the Application Load Balancer.
19. Create the HTTP listener.
20. Create the EC2 Launch Template.
21. Create the Auto Scaling Group.
22. Create the RDS Security Group.
23. Create the RDS DB Subnet Group.
24. Create the MySQL RDS instance.

---

## 🔐 Security Groups

The project separates network access using dedicated Security Groups.

### ALB Security Group

Allows HTTP traffic from the internet:

```text
Inbound:
TCP 80
Source: 0.0.0.0/0
```

### Web Security Group

Allows HTTP traffic only from the ALB Security Group:

```text
Inbound:
TCP 80
Source: ALB Security Group
```

### RDS Security Group

Allows MySQL traffic only from the Web Security Group:

```text
Inbound:
TCP 3306
Source: Web Security Group
```

This creates the following communication path:

```text
Internet
   │
   │ HTTP : 80
   ▼
ALB
   │
   │ HTTP : 80
   ▼
EC2 Web Servers
   │
   │ MySQL : 3306
   ▼
RDS
```

---

## 📈 Auto Scaling

The Auto Scaling Group is configured with:

```text
Minimum Capacity : 2
Desired Capacity : 2
Maximum Capacity : 4
```

The EC2 instances are launched inside the private subnets and are automatically registered with the Target Group used by the Application Load Balancer.

---

## 🗄️ Amazon RDS

The project creates an Amazon RDS MySQL database with:

```text
Engine         : MySQL
Instance Class : db.t3.micro
Storage        : 10 GB
Multi-AZ       : Enabled
```

The RDS database is placed in a DB Subnet Group using the private subnets.

---

## 🌐 Application Load Balancer

The Application Load Balancer is configured as:

```text
Type      : Application Load Balancer
Scheme    : Internet-facing
Protocol  : HTTP
Port      : 80
```

The ALB forwards incoming requests to the Target Group containing the EC2 web servers.

---

## 🖥️ Deployment Output

The script provides status messages during deployment and displays the ALB DNS name after successful creation.

![Deployment Output](docs/deployment-output.png)

Example:

```text
[+] VPC created successfully
[+] Public Subnets have been created successfully
[+] Private Subnets have been created successfully
[+] Internet Gateway has been created successfully
[+] NAT GW created
[+] ALB is available now
[+] The Application Load Balancer has been created successfully
[+] ASG created successfully
[+] RDS DB Security group created successfully
[+] The RDS Instance DB has been created successfully

================================
Infrastructure Created Successfully!
ALB DNS: your-load-balancer-dns
================================
```

---

## 📸 AWS Console

### Application Load Balancer

![Application Load Balancer](docs/load-balancer.png)

### Auto Scaling Group

![Auto Scaling Group](docs/auto-scaling.png)

### Amazon RDS

![Amazon RDS](docs/rds.png)

---

## ⚙️ Prerequisites

Before running the project, make sure you have:

* Python 3.x
* An AWS account
* AWS CLI configured
* Appropriate IAM permissions
* An existing EC2 Key Pair
* A valid AMI ID
* A configured AWS Region

---

## 📦 Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/aws_web_automation.git
```

Enter the project directory:

```bash
cd aws_web_automation
```

Create a virtual environment:

### Windows

```powershell
python -m venv venv
```

Activate it:

```powershell
venv\Scripts\activate
```

Install the dependencies:

```powershell
pip install -r requirements.txt
```

---

## ⚙️ Configuration

Update `config.py` with your AWS configuration.

Example:

```python
REGION = "us-east-1"

VPC_CIDR = "10.0.0.0/16"

PUBLIC_SUBNET_A = "10.0.1.0/24"
PUBLIC_SUBNET_B = "10.0.2.0/24"

PRIVATE_SUBNET_A = "10.0.3.0/24"
PRIVATE_SUBNET_B = "10.0.4.0/24"

az_a = "us-east-1a"
az_b = "us-east-1b"

instance_type = "t2.micro"
ami_id = "YOUR_AMI_ID"
```

Use values appropriate for your AWS environment.

---

## 🔑 Database Password

The RDS password is provided through an environment variable instead of being hardcoded in the source code.

### Windows PowerShell

```powershell
$env:DB_MASTER_PASSWORD="YOUR_STRONG_PASSWORD"
```

Then run:

```powershell
python main.py
```

**Never commit database passwords, AWS credentials, or private keys to GitHub.**

---

## ▶️ Run the Project

After configuring AWS credentials and the project settings:

```bash
python main.py
```

The script will automatically create the required AWS infrastructure.

After successful deployment, the ALB DNS name will be displayed in the terminal.

---

## 🧹 Cleanup

This project creates AWS resources that may incur charges.

After finishing your testing, remove the resources if they are no longer needed.

Resources to review include:

* RDS
* NAT Gateway
* Elastic IP
* Load Balancer
* Auto Scaling Group
* EC2 instances
* Target Group
* Security Groups
* Subnets
* Route Tables
* Internet Gateway
* VPC

> **Important:** Verify the resources in the AWS Console before deleting them.

---

## 🔒 Security Notes

* Do not commit AWS access keys or secret keys.
* Do not commit the RDS password.
* Keep private keys out of the repository.
* Use environment variables for sensitive values.
* Review IAM permissions before deployment.
* Review Security Group rules before using the project in production.
* This project is intended primarily as an educational and portfolio project.

---

## 🛠️ Technologies

```text
Python
Boto3
Amazon VPC
Amazon EC2
Application Load Balancer
Auto Scaling
Amazon RDS
MySQL
AWS Networking
```

---

## 🚀 Future Improvements

* Infrastructure as Code using Terraform or AWS CloudFormation.
* HTTPS using AWS Certificate Manager.
* Custom domain using Route 53.
* CloudWatch monitoring and alarms.
* AWS Secrets Manager for database credentials.
* IAM Roles for EC2.
* Advanced Auto Scaling policies.
* Automated cleanup functionality.
* CI/CD pipeline using GitHub Actions.

---

## 👨‍💻 Author

**Youssef Ashraf**

---

## 📄 License

This project is intended for educational and portfolio purposes.