import os
import boto3
from config import(
    REGION ,
    VPC_CIDR,
    PUBLIC_SUBNET_A,
    PUBLIC_SUBNET_B,
    PRIVATE_SUBNET_A,
    PRIVATE_SUBNET_B,
    az_a,
    az_b,
    instance_type,
    ami_id
)

#===========================================
# AWS CLIENTS
#===========================================
ec2 = boto3.client('ec2', region_name=REGION)
autoscaling = boto3.client('autoscaling', region_name=REGION)
elb = boto3.client('elbv2', region_name=REGION)
rds = boto3.client('rds', region_name=REGION)

#===========================================
# VPC
#===========================================
def create_vpc():
    response = ec2.create_vpc(
        CidrBlock=VPC_CIDR,
        TagSpecifications=[
            {
                'ResourceType': 'vpc',
                'Tags': [
                    { 'Key': 'Name', 'Value': 'steveVPC' },
                ]
            },
        ],
    )
    vpc_id = response['Vpc']['VpcId']
    print(f'[+] VPC created successfully: {vpc_id}')
    return vpc_id

#===========================================
# PUBLIC SUBNET AND PUBLIC IP AUTO ASSIGNED
#===========================================
def create_public_subnet(vpc_id):
    public_subnet_ids=[]
    cidrs = [PUBLIC_SUBNET_A,PUBLIC_SUBNET_B]
    azs = [az_a,az_b]
    for i , z in zip(cidrs,azs) :
        response = ec2.create_subnet(
            AvailabilityZone=z,
            CidrBlock=i,
            VpcId=vpc_id,
        )
        public_subnet_ids.append(response['Subnet']['SubnetId'])

    print(f'[+] Public Subnets have been created successfully , their ids are {public_subnet_ids[0]} and {public_subnet_ids[1]}')

    for subnet in public_subnet_ids :
        ec2.modify_subnet_attribute(
            SubnetId=subnet,
            MapPublicIpOnLaunch={ 'Value': True }
        )
        print(f'[+] Auto public IP enabled for subnet: {subnet}')

    return public_subnet_ids

#===========================================
# CREATE PRIVATE SUBNET
#===========================================
def create_private_subnet(vpc_id):
    private_subnet_ids=[]
    cidrs = [PRIVATE_SUBNET_A,PRIVATE_SUBNET_B]
    azs = [az_a,az_b]
    for i , z in zip(cidrs,azs) :
        response = ec2.create_subnet(
            AvailabilityZone=z,
            CidrBlock=i,
            VpcId=vpc_id,
        )
        private_subnet_ids.append(response['Subnet']['SubnetId'])

    print(f'[+] Private Subnets have been created successfully , their ids are {private_subnet_ids[0]} and {private_subnet_ids[1]}')
    return private_subnet_ids

#===========================================
# IGW AND ATTACH TO VPC
#===========================================
def create_igw(vpc_id):
    response = ec2.create_internet_gateway()
    igw_id = response['InternetGateway']['InternetGatewayId']

    ec2.attach_internet_gateway(
        InternetGatewayId=igw_id,
        VpcId=vpc_id,
    )
    print(f"[+] Internet Gateway has been created successfully , its id is {igw_id}")
    return igw_id

#===========================================
# CREATE PUBLIC ROUTE TABLE AND ASSOCIATE TO PUBLIC SUBNET AND CREATE DEFAULT ROUTE IGW
#===========================================
def create_public_route_table(vpc_id , public_subnet_ids, igw_id):
    response = ec2.create_route_table(
        VpcId=vpc_id,
    )
    public_rt_id = response['RouteTable']['RouteTableId']

    for subnet in public_subnet_ids:
        ec2.associate_route_table(
            SubnetId=subnet,
            RouteTableId=public_rt_id,
        )

    ###CREATE DEFAULT ROUTE IGW###
    ec2.create_route(
        RouteTableId=public_rt_id,
        DestinationCidrBlock='0.0.0.0/0',
        GatewayId=igw_id,
    )
    print(f"[+] The New Route Table for public subnets have been created successfully with id {public_rt_id}")
    return public_rt_id

#===========================================
# CREATE NAT GW AND ASSOCIATE WITH PUBLIC SUBNET
#===========================================
def create_nat_gateway(public_subnet_ids):
    response = ec2.allocate_address(Domain='vpc')
    allocation_id = response['AllocationId']  # Allocates an Elastic IP address to NAT Gateway

    nat_subnet_id = public_subnet_ids[0]

    response2 = ec2.create_nat_gateway(
        AllocationId=allocation_id,
        SubnetId=nat_subnet_id
    )
    nat_gateway_id = response2['NatGateway']['NatGatewayId']
    print(f'[+] NAT GW created..ID : {nat_gateway_id}')
    return nat_gateway_id

#===========================================
# WAIT FOR NAT
#===========================================
def wait_for_nat(nat_gateway_id):
    print("waiting for NAT gateway to be available...")
    waiter = ec2.get_waiter('nat_gateway_available')
    waiter.wait(
        NatGatewayIds=[
            nat_gateway_id,
        ],
    )
    print(f"[+] NAT gateway {nat_gateway_id} has been available")

#===========================================
# CREATE PRIVATE ROUTE TABLE AND ASSOCIATE TO PRIVATE SUBNETS
#===========================================
def create_private_route_table(vpc_id , private_subnet_ids):
    response = ec2.create_route_table(
        VpcId=vpc_id,
    )
    private_rt_id = response['RouteTable']['RouteTableId']

    for subnet in private_subnet_ids:
        ec2.associate_route_table(
            SubnetId=subnet,
            RouteTableId=private_rt_id
        )
    print(f"[+] Private route table created successfully: {private_rt_id}")
    return private_rt_id

#===========================================
# CREATE DEFAULT ROUTE NAT GW
#===========================================
def create_default_route_nat(private_rt_id, nat_gateway_id):
    ec2.create_route(
        RouteTableId=private_rt_id,
        DestinationCidrBlock='0.0.0.0/0',
        NatGatewayId=nat_gateway_id,
    )
    print(f"[+] Private route table default route created via NAT Gateway: {nat_gateway_id}")

#===========================================
# CREATE SECURITY GROUP TO EC2 "webSG"
#===========================================
def create_websg(vpc_id):
    response = ec2.create_security_group(
        Description='Security group for Web EC2 instances',
        GroupName='private-webSGP',
        VpcId=vpc_id,
        TagSpecifications=[
            {
                'ResourceType': 'security-group',
                'Tags': [
                    { 'Key': 'Name', 'Value': 'webSG' },
                ]
            },
        ],
    )
    websg_id = response['GroupId']
    print(f'[+] Web Security Group created successfully: {websg_id}')
    return websg_id


#===========================================
# READING USER DATA
#===========================================
def reading_user_data():
    with open ('user_data_script.txt') as file :
        user_data = file.read()
    return user_data

#===========================================
# CREATE TARGET GROUP
#===========================================
def target_group(vpc_id):
    response = elb.create_target_group(
        Name='webTG',
        Protocol='HTTP',
        Port=80,
        VpcId=vpc_id,
        HealthCheckProtocol='HTTP',
        HealthCheckPort='80',
        HealthCheckEnabled=True,
    )
    target_group_arn = response['TargetGroups'][0]['TargetGroupArn']
    print(f"Target Group ARN is {target_group_arn}")
    return target_group_arn

#===========================================
# CREATE ALB SECURITY GROUP
#===========================================
def alb_security_group(vpc_id):
    response = ec2.create_security_group(
        Description='SG for Load Balancer',
        GroupName='albSG',
        VpcId=vpc_id,)
    alb_security_group_id = response['GroupId']
    print(f"[+] ALB Security Group created successfully: {alb_security_group_id}")
    return alb_security_group_id

#===========================================
# CREATE ALB SECURITY GROUP INBOUND AND OUTBOUND
#===========================================
def elb_rules(alb_security_group_id,websg_id):
    ec2.authorize_security_group_ingress(
        GroupId=alb_security_group_id,
        IpPermissions=[
            {
                'IpProtocol': 'tcp',
                'FromPort': 80,
                'ToPort': 80,
                'IpRanges': [
                    {
                        'Description': 'HTTP access',
                        'CidrIp': '0.0.0.0/0',
                    },
                ]
            }
        ]
    )

    ec2.authorize_security_group_egress(
        GroupId=alb_security_group_id,
        IpPermissions=[
            {
                'IpProtocol': 'tcp',
                'FromPort': 80,
                'ToPort': 80,
                'UserIdGroupPairs': [
                    { 'GroupId': websg_id, },
                ],
            },
        ]
    )
    print (f'[+] ALB SG with id {alb_security_group_id} rules created..')

#===========================================
# ALLOW ALB TO ACCESS WEB EC2
#===========================================
def allow_alb_to_websg(websg_id, alb_sg_id):
    ec2.authorize_security_group_ingress(
        GroupId=websg_id,
        IpPermissions=[
            {
                'IpProtocol': 'tcp',
                'FromPort': 80,
                'ToPort': 80,
                'UserIdGroupPairs': [
                    {
                        'GroupId': alb_sg_id,
                        'Description': 'Allow HTTP from ALB'
                    }
                ]
            }
        ]
    )
    print(f'[+] ALB is now allowed to access Web SG on port 80')

#===========================================
# CREATE ALB
#===========================================
def create_alb(alb_security_group_id,public_subnet_ids):
    response= elb.create_load_balancer(
        Name='webALB',
        Subnets=public_subnet_ids ,
        SecurityGroups=[
            alb_security_group_id,
        ],
        Scheme='internet-facing',
        Type='application',
        IpAddressType='ipv4',
    )
    load_balancer_arn = response['LoadBalancers'][0]['LoadBalancerArn']
    load_balancer_dns = response['LoadBalancers'][0]['DNSName']

    print("creating alb please wait...")
    waiter = elb.get_waiter('load_balancer_available')
    waiter.wait(
        LoadBalancerArns=[
            load_balancer_arn,
        ],
    )
    print("alb is available now ")
    print(f"[+] The Application Load Balancer has been created successfully , its arn is {load_balancer_arn} and its DNS is {load_balancer_dns}")
    return load_balancer_arn, load_balancer_dns

#===========================================
# CREATE ALB listener
#===========================================
def listener_alb(load_balancer_arn,target_group_arn):
    elb.create_listener(
        LoadBalancerArn=load_balancer_arn,
        Protocol='HTTP',
        Port=80,
        DefaultActions=[
            {
                'Type': 'forward',
                'TargetGroupArn': target_group_arn
            }
        ]
    )
    print("[+] ALB listener created successfully on port 80")

#===========================================
# CREATE Launch Template and SCALING GROUP
#===========================================
def auto_scaling(websg_id, target_group_arn, private_subnet_ids, user_data):
    import base64
    user_data_b64 = base64.b64encode(user_data.encode('utf-8')).decode('utf-8')
    ec2.create_launch_template(
        LaunchTemplateName='my-launch-template',
        LaunchTemplateData={
            'ImageId': ami_id,
            'KeyName': 'steve',
            'SecurityGroupIds': [
                websg_id,
            ],
            'InstanceType': instance_type,
            'UserData': user_data_b64,
            'BlockDeviceMappings': [
                {
                    'DeviceName': '/dev/xvda',
                    'Ebs': {
                        'DeleteOnTermination': True,
                        'Encrypted': True,
                        'VolumeSize': 8,
                        'VolumeType': 'gp2'
                    }
                }
            ]
        }
    )

    # Create Auto Scaling Group
    response = autoscaling.create_auto_scaling_group(
        AutoScalingGroupName='Steve_Scaling_Group',
        LaunchTemplate={
            'LaunchTemplateName': 'my-launch-template',
            'Version': '$Latest'
        },
        MinSize=2,
        MaxSize=4,
        DesiredCapacity=2,
        VPCZoneIdentifier=','.join(private_subnet_ids),
        AvailabilityZones=[
            az_a,
            az_b,
        ],
        TargetGroupARNs=[
            target_group_arn,
        ],
    )
    print("[+] ASG created successfully")

#===========================================
# Create a DB security group
#===========================================
def db_sec(vpc_id,websg_id):
    response = ec2.create_security_group(
        Description='DB security group',
        GroupName='DB_SECURITY_GROUP',
        VpcId=vpc_id,
    )
    db_sec_id = response['GroupId']

    ec2.authorize_security_group_ingress(
        GroupId=db_sec_id,
        IpPermissions=[
            {
                'IpProtocol': 'tcp',
                'FromPort': 3306,
                'ToPort': 3306,
                'UserIdGroupPairs': [
                    { 'GroupId': websg_id, }
                ],
            }
        ]
    )
    print("[+] RDS DB Security group created successfully")
    return db_sec_id

#===========================================
# Create the DB Subnet Group
#===========================================
def db_subnet_group(private_subnet_ids):
    rds.create_db_subnet_group(
        DBSubnetGroupName='RDS_Subnet_GUP',
        DBSubnetGroupDescription='Create the DB Subnet Group',
        SubnetIds=private_subnet_ids
    )
    print("[+] RDS DB Subnet Group created successfully")

#===========================================
# Launch The Multi-AZ RDS database
#===========================================
def launch_db(db_sec_id):
    db_password = os.environ.get('DB_MASTER_PASSWORD')
    if not db_password:
        raise ValueError(
            "DB_MASTER_PASSWORD environment variable is not set. "
            "Set it to a strong password before creating the RDS instance."
        )

    response = rds.create_db_instance(
        DBInstanceIdentifier='SS-DBInstance',
        DBInstanceClass='db.t3.micro',
        Engine='mysql',
        AllocatedStorage=10,
        MasterUsername='admin',
        MasterUserPassword=db_password,
        DBSubnetGroupName='RDS_Subnet_GUP',
        VpcSecurityGroupIds=[db_sec_id, ],
        MultiAZ=True
    )
    rds_arn = response['DBInstance']['DBInstanceArn']

    waiter = rds.get_waiter('db_instance_available')
    print("RDS Instance is being started ......")
    waiter.wait(DBInstanceIdentifier='SS-DBInstance')

    print( f"[+] The RDS Instance DB has been created successfully , its arn is {rds_arn}")
    return rds_arn


def main():
    # 1. VPC
    vpc_id = create_vpc()

    # 2. Public Subnets
    public_subnet_ids = create_public_subnet(vpc_id)

    # 3. Private Subnets
    private_subnet_ids = create_private_subnet(vpc_id)

    # 4. Internet Gateway
    igw_id = create_igw(vpc_id)

    # 5. Public Route Table
    public_rt_id = create_public_route_table(
        vpc_id, public_subnet_ids, igw_id
    )

    # 6. NAT Gateway
    nat_gateway_id = create_nat_gateway(public_subnet_ids)

    # 7. Wait for NAT
    wait_for_nat(nat_gateway_id)

    # 8. Private Route Table
    private_rt_id = create_private_route_table(
        vpc_id, private_subnet_ids
    )

    # 9. NAT Route
    create_default_route_nat(
        private_rt_id, nat_gateway_id
    )

    # 10. Web Security Group
    websg_id = create_websg(vpc_id)

    # 11. User Data (used by the Auto Scaling Group's launch template)
    user_data = reading_user_data()

    # 12. Target Group (instances register automatically via the ASG)
    target_group_arn = target_group(vpc_id)

    # 13. ALB Security Group
    alb_sg_id = alb_security_group(vpc_id)

    # Allow ALB to access EC2
    allow_alb_to_websg(websg_id, alb_sg_id)

    # 14. ALB Rules
    elb_rules(
        alb_sg_id, websg_id
    )

    # 15. ALB
    load_balancer_arn, load_balancer_dns = create_alb(
        alb_sg_id, public_subnet_ids
    )

    # 16. Listener
    listener_alb(
        load_balancer_arn, target_group_arn
    )

    # 17. Auto Scaling (this is now the only thing that launches EC2 instances)
    auto_scaling(
        websg_id,
        target_group_arn,
        private_subnet_ids,
        user_data,
    )

    # 18. DB Security Group
    db_sec_id = db_sec(
        vpc_id, websg_id
    )

    # 19. DB Subnet Group
    db_subnet_group(
        private_subnet_ids
    )

    # 20. RDS
    launch_db(db_sec_id)

    print("================================")
    print("Infrastructure Created Successfully!")
    print("ALB DNS:", load_balancer_dns)
    print("================================")


if __name__ == "__main__":
    main()
