import tinker

service_client = tinker.ServiceClient()
training_path = "tinker://ed8f11d8-932f-5c4e-8d0b-673d6f960a5b:train:0/weights/qwen3_epoch_3_optimized"

print(f"Loading training checkpoint: {training_path}")
training_client = service_client.create_training_client_from_state(training_path)

print("Creating sampler checkpoint...")
sampler_path = training_client.save_weights_for_sampler("final").result().path
print(f"SUCCESS! Sampler path: {sampler_path}")

# Download immediately
import urllib.request
rest_client = service_client.create_rest_client()
future = rest_client.get_checkpoint_archive_url_from_tinker_path(sampler_path)
url_response = future.result()
urllib.request.urlretrieve(url_response.url, "qwen3_epoch3_final.tar")
print("Downloaded: qwen3_epoch3_final.tar")
