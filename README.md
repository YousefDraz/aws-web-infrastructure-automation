# AWS Web Infrastructure Automation

A Python automation project that provisions a scalable and highly available web infrastructure on AWS using **Boto3**.

## 🚀 Project Overview

This project automates the deployment of a complete web application infrastructure on AWS instead of creating the resources manually through the AWS Console.

The infrastructure includes networking, security, compute, load balancing, auto scaling, and a Multi-AZ database.

## 🏗️ AWS Architecture

The project creates the following architecture:

```text
                         Internet
                            │
                            ▼
                   Internet Gateway
                            │
                  ┌─────────┴─────────┐
                  │                   │
                  ▼                   ▼
            Public Subnet A     Public Subnet B
                  │                   │
                  │              NAT Gateway
                  │                   │
                  └─────────┬─────────┘
                            │
                            ▼
                    Private Subnets
                            │
                            ▼
                    Auto Scaling Group
                            │
                         EC2 Instances
                            │
                            ▼
                       Application
                       Load Balancer
                            │
                            ▼
                     Multi-AZ RDS
```

## ⚙️ What This Project Creates

### Networking

* VPC
* Public Subnets
* Private Subnets
* Internet Gateway
* Public Route Table
* Private Route Table
* NAT Gateway

### Security

* Security Groups
* HTTP (Port 80)
* HTTPS (Port 443)
* SSH (Port 22)
* Database access restricted to the Web Security Group

### Compute

* EC2 Instances
* User Data scripts
* Application Load Balancer
* Target Group
* Auto Scaling Group

### Database

* RDS
* DB Subnet Group
* Multi-AZ deployment

## 🛠️ Technologies Used

* Python
* Boto3
* Amazon VPC
* Amazon EC2
* Application Load Balancer
* Auto Scaling
* Amazon RDS
* AWS Security Groups
* AWS IAM

## 📁 Project Structure

```text
aws-web-automation/
│
├── main.py
├── config.py
├── requirements.txt
├── user_data_script1.txt
├── user_data_script2.txt
├── .gitignore
└── README.md
```

## 🔧 Requirements

* Python 3.x
* AWS Account
* AWS CLI
* Configured AWS credentials
* Boto3

## 🚀 Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/aws-web-automation.git
cd aws-web-automation
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install the required packages:

```bash
pip install -r requirements.txt
```

## 🔐 AWS Configuration

Configure your AWS credentials using the AWS CLI:

```bash
aws configure
```

You will be asked for:

```text
AWS Access Key ID
AWS Secret Access Key
Default region
Output format
```

**Never store AWS credentials directly in the source code or commit them to GitHub.**

## ▶️ Run the Project

Run the automation script:

```bash
python main.py
```

The script will create the AWS infrastructure step by step.

## 🎯 Project Goal

The goal of this project is to demonstrate how AWS infrastructure can be automated using Python and Boto3 while applying important cloud concepts such as:

* High Availability
* Multi-AZ architecture
* Network isolation
* Security Groups
* Load Balancing
* Auto Scaling
* Database High Availability
* Infrastructure Automation

## 📌 Notes

This project is intended for learning and demonstration purposes.

AWS resources may incur charges. Make sure to terminate the resources after testing if they are no longer needed.
