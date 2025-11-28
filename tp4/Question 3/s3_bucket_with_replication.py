#!/usr/bin/env python3
"""
Secure S3 Bucket with replication - US-EAST-1
Updated for Exercise 3.3 with S3 replication
"""

from troposphere import Template, Ref, Output, Sub, Parameter, GetAtt
from troposphere.s3 import (
    Bucket, 
    PublicAccessBlockConfiguration, 
    ServerSideEncryptionRule, 
    ServerSideEncryptionByDefault, 
    VersioningConfiguration, 
    BucketEncryption,
    ReplicationConfiguration,
    ReplicationRules,
    ReplicationDestination,
    ReplicationRule
)
from troposphere.iam import Role, Policy
import time

# Initialize template
template = Template()
template.set_description("Secure S3 Bucket with replication to polystudents3-back - us-east-1")

# Parameters
template.add_parameter(Parameter(
    "BucketName",
    Type="String",
    Default="polystudens3",
    Description="S3 bucket name"
))

template.add_parameter(Parameter(
    "DestinationBucketName", 
    Type="String",
    Default="polystudents3-back",
    Description="Destination S3 bucket name for replication"
))

template.add_parameter(Parameter(
    "KMSKeyARN",
    Type="String",
    Default="arn:aws:kms:us-east-1:983201656846:key/alias/aws/s3",
    Description="KMS Key ARN for encryption"
))

# S3 Buckets
source_bucket = template.add_resource(
    Bucket(
        "S3SourceBucket",
        DeletionPolicy="Retain",
        BucketName=Ref("BucketName"),
        AccessControl="Private",
        PublicAccessBlockConfiguration=PublicAccessBlockConfiguration(
            BlockPublicAcls=True,
            BlockPublicPolicy=True,
            IgnorePublicAcls=True,
            RestrictPublicBuckets=True
        ),
        BucketEncryption=BucketEncryption(
            ServerSideEncryptionConfiguration=[
                ServerSideEncryptionRule(
                    ServerSideEncryptionByDefault=ServerSideEncryptionByDefault(
                        SSEAlgorithm="aws:kms",
                        KMSMasterKeyID=Ref("KMSKeyARN")
                    )
                )
            ]
        ),
        VersioningConfiguration=VersioningConfiguration(
            Status="Enabled"
        )
    )
)

destination_bucket = template.add_resource(
    Bucket(
        "S3DestinationBucket",
        DeletionPolicy="Retain",
        BucketName=Ref("DestinationBucketName"),
        AccessControl="Private",
        PublicAccessBlockConfiguration=PublicAccessBlockConfiguration(
            BlockPublicAcls=True,
            BlockPublicPolicy=True,
            IgnorePublicAcls=True,
            RestrictPublicBuckets=True
        ),
        BucketEncryption=BucketEncryption(
            ServerSideEncryptionConfiguration=[
                ServerSideEncryptionRule(
                    ServerSideEncryptionByDefault=ServerSideEncryptionByDefault(
                        SSEAlgorithm="aws:kms",
                        KMSMasterKeyID=Ref("KMSKeyARN")
                    )
                )
            ]
        ),
        VersioningConfiguration=VersioningConfiguration(
            Status="Enabled"
        )
    )
)

# IAM Role for S3 Replication
replication_role = template.add_resource(
    Role(
        "S3ReplicationRole",
        AssumeRolePolicyDocument={
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Principal": {
                        "Service": "s3.amazonaws.com"
                    },
                    "Action": "sts:AssumeRole"
                }
            ]
        },
        Path="/",
        Policies=[
            Policy(
                PolicyName="S3ReplicationPolicy",
                PolicyDocument={
                    "Version": "2012-10-17",
                    "Statement": [
                        {
                            "Effect": "Allow",
                            "Action": [
                                "s3:GetReplicationConfiguration",
                                "s3:ListBucket"
                            ],
                            "Resource": [
                                Sub("arn:aws:s3:::${BucketName}")
                            ]
                        },
                        {
                            "Effect": "Allow",
                            "Action": [
                                "s3:GetObjectVersionForReplication",
                                "s3:GetObjectVersionAcl",
                                "s3:GetObjectVersionTagging"
                            ],
                            "Resource": [
                                Sub("arn:aws:s3:::${BucketName}/*")
                            ]
                        },
                        {
                            "Effect": "Allow",
                            "Action": [
                                "s3:ReplicateObject",
                                "s3:ReplicateDelete",
                                "s3:ReplicateTags"
                            ],
                            "Resource": [
                                Sub("arn:aws:s3:::${DestinationBucketName}/*")
                            ]
                        }
                    ]
                }
            )
        ]
    )
)

# Replication Configuration
replication_config = template.add_resource(
    Bucket(
        "S3SourceBucketWithReplication",
        DeletionPolicy="Retain", 
        BucketName=Ref("BucketName"),
        AccessControl="Private",
        PublicAccessBlockConfiguration=PublicAccessBlockConfiguration(
            BlockPublicAcls=True,
            BlockPublicPolicy=True,
            IgnorePublicAcls=True,
            RestrictPublicBuckets=True
        ),
        BucketEncryption=BucketEncryption(
            ServerSideEncryptionConfiguration=[
                ServerSideEncryptionRule(
                    ServerSideEncryptionByDefault=ServerSideEncryptionByDefault(
                        SSEAlgorithm="aws:kms",
                        KMSMasterKeyID=Ref("KMSKeyARN")
                    )
                )
            ]
        ),
        VersioningConfiguration=VersioningConfiguration(
            Status="Enabled"
        ),
        ReplicationConfiguration=ReplicationConfiguration(
            Role=GetAtt(replication_role, "Arn"),
            Rules=[
                ReplicationRule(
                    Id="FullBucketReplication",
                    Status="Enabled",
                    Priority=1,
                    DeleteMarkerReplication={"Status": "Enabled"},
                    Destination=ReplicationDestination(
                        Bucket=Sub("arn:aws:s3:::${DestinationBucketName}"),
                        StorageClass="STANDARD"
                    )
                )
            ]
        )
    )
)

# Outputs
template.add_output(
    Output(
        "S3SourceBucketName",
        Description="Source S3 Bucket Name",
        Value=Ref(source_bucket)
    )
)

template.add_output(
    Output(
        "S3DestinationBucketName", 
        Description="Destination S3 Bucket Name",
        Value=Ref(destination_bucket)
    )
)

template.add_output(
    Output(
        "S3SourceBucketARN",
        Description="Source S3 Bucket ARN", 
        Value=Sub("arn:aws:s3:::${S3SourceBucket}")
    )
)

template.add_output(
    Output(
        "S3DestinationBucketARN",
        Description="Destination S3 Bucket ARN",
        Value=Sub("arn:aws:s3:::${S3DestinationBucket}")  
    )
)

template.add_output(
    Output(
        "ReplicationRoleARN",
        Description="S3 Replication Role ARN",
        Value=GetAtt(replication_role, "Arn")
    )
)

# Generate CloudFormation template
if __name__ == "__main__":
    with open("s3_bucket_replication_template.yaml", "w") as f:
        f.write(template.to_yaml())
    print("S3 Bucket with replication template generated: s3_bucket_replication_template.yaml")