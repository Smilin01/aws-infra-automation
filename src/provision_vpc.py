import boto3
import time
import sys

# Initialize Boto3 EC2 resource
ec2 = boto3.resource('ec2', region_name='us-east-1')

def create_infrastructure():
    try:
        print("🚀 Starting Infrastructure Provisioning...")

        # 1. Create VPC
        print("Creating VPC...")
        vpc = ec2.create_vpc(CidrBlock='10.0.0.0/16')
        vpc.create_tags(Tags=[{"Key": "Name", "Value": "DevOps-Portfolio-VPC"}])
        vpc.wait_until_available()
        print(f"✅ VPC Created: {vpc.id}")

        # 2. Create Internet Gateway
        print("Creating Internet Gateway...")
        igw = ec2.create_internet_gateway()
        vpc.attach_internet_gateway(InternetGatewayId=igw.id)
        print(f"✅ Internet Gateway Created: {igw.id}")

        # 3. Create Public Subnet
        print("Creating Public Subnet...")
        subnet = vpc.create_subnet(CidrBlock='10.0.1.0/24', AvailabilityZone='us-east-1a')
        subnet.create_tags(Tags=[{"Key": "Name", "Value": "Public-Subnet"}])
        print(f"✅ Subnet Created: {subnet.id}")

        # 4. Create Route Table & Route
        print("Configuring Route Table...")
        route_table = vpc.create_route_table()
        route_table.create_route(DestinationCidrBlock='0.0.0.0/0', GatewayId=igw.id)
        route_table.associate_with_subnet(SubnetId=subnet.id)
        print("✅ Route Table Configured.")

        # 5. Launch EC2 Instance
        print("Launching EC2 Instance...")
        instances = ec2.create_instances(
            ImageId='ami-0c7217cdde317cfec', # Ubuntu Server 22.04 LTS (Update this for your region!)
            InstanceType='t2.micro',
            MaxCount=1,
            MinCount=1,
            NetworkInterfaces=[{
                'SubnetId': subnet.id,
                'DeviceIndex': 0,
                'AssociatePublicIpAddress': True,
                'Groups': [vpc.create_security_group(GroupName='WebAccess', Description='Allow HTTP').id]
            }],
            TagSpecifications=[{'ResourceType': 'instance', 'Tags': [{'Key': 'Name', 'Value': 'DevOps-Web-Server'}]}]
        )
        
        instance = instances[0]
        print("Waiting for instance to initialize...")
        instance.wait_until_running()
        instance.reload()
        
        print(f"🎉 Infrastructure successfully deployed!")
        print(f"Instance ID: {instance.id}")
        print(f"Public IP: {instance.public_ip_address}")

    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    create_infrastructure()