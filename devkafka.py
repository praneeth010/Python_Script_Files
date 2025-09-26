import subprocess

# Namespace and pod details
namespace = "dev"
pod_name = "crs-kafka-0"
bootstrap_server = "kafka-cluster-dev:9092"
topics_file_in_pod = "/tmp/topics.txt"

# Output file to save partition details
output_file = "kafka_partitions_data.txt"

# Step 1: Get topics list from the pod
get_topics_cmd = f"kubectl exec -n {namespace} {pod_name} -- cat {topics_file_in_pod}"
result = subprocess.run(get_topics_cmd, shell=True, capture_output=True, text=True)

if result.returncode != 0:
    print("Error fetching topics:", result.stderr)
    exit(1)

topics = result.stdout.strip().splitlines()

if not topics:
    print("No topics found in", topics_file_in_pod)
    exit(1)

# Step 2: Open output file
with open(output_file, "w") as f:
    for topic in topics:
        topic = topic.strip()
        if not topic:
            continue
        
        print(f"Collecting partitions for topic: {topic}")
        describe_cmd = (
            f"kubectl exec -n {namespace} {pod_name} -- "
            f"bash -c \"kafka-topics.sh --describe --bootstrap-server {bootstrap_server} --topic {topic}\""
        )

        desc_result = subprocess.run(describe_cmd, shell=True, capture_output=True, text=True)
        
        if desc_result.returncode == 0:
            f.write(f"\n===== Topic: {topic} =====\n")
            f.write(desc_result.stdout)
        else:
            f.write(f"\n===== Topic: {topic} (Error) =====\n")
            f.write(desc_result.stderr)

print(f"\n✅ All partition data saved to {output_file}")
