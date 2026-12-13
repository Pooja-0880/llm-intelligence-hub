import csv
import json
import time
import urllib.request
import urllib.error

from datetime import datetime, timezone
from pathlib import Path

# configuration

PROJECT_ROOT = Path(__file__).resolve().parent
DATASET_PATH = (PROJECT_ROOT / "datasets" / "benchmark_prompts.json")
RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
API_URL = "http://127.0.0.1:8000/api/v1/chat"
RUNS_PER_PROMPT = 3
WARMUP_RUNS = 1
REQUEST_TIMEOUT = 180

# Load benchmark dataset 
def load_dataset():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)
    print(f"Loaded {len(dataset)} benchmark prompts.")
    return dataset

# send request to llm api

def send_request(prompt):
    payload = {"prompt":prompt}
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(API_URL, data=data, headers = {"Content-Type": "application/json"}, method = "POST")
    
    start_time = time.perf_counter()
    
    try: 
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
            result = json.loads(response.read().decode("utf-8"))
        
        elapsed = (time.perf_counter() - start_time) * 1000
        
        return {
            "success": True,
            "latency_ms": round(elapsed,2),
            "response": result.get("response", ""),
            "model": result.get("model", "unknown"),
            "prompt_tokens": result.get("prompt_tokens"),
            "completion_tokens": result.get("completion_tokens"), 
        }
    
    except urllib.error.HTTPError as error: 
        message = error.read().decode("utf-8", errors = "replace")
        return {
            "success": False,
            "latency_ms": None, 
            "response": "",
            "model": "",
            "prompt_tokens": None, 
            "completion_tokens":None,
            "error": f"HTTP {error.code} : {message}"  
                }
        
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        return {
            "success": False,
            "latency_ms": None, 
            "response":"",
            "model":"",
            "prompt_tokens": None, 
            "completion_tokens": None, 
            "error": str(error)
        }
        
    except (ValueError, json.JSONDecodeError) as error:
        return {
            "success": False,
            "latency_ms": None, 
            "response":"",
            "model":"",
            "prompt_tokens": None,
            "completion_tokens": None, 
            "error": f"Invalid API response: {error}"
        }
        
# execute benchmark 
def run_benchmark():
    dataset = load_dataset()
    all_results = []
    
    for test_case in dataset:
        prompt_id = test_case['id']
        category = test_case['category']
        prompt = test_case['prompt']
        print("\n" + "="*55)
        
        print(f"Testing: {prompt_id}")
        print(f"Category: {category}")
        print("Running warmup...") 
        
        warmup = send_request(prompt)
        
        if not warmup['success']:
            print("Warmup failed: ", warmup['error'])
            print("Skipping this test case.")
            continue
    
        # actual cases execution
        for run_number in range(1, RUNS_PER_PROMPT+1):
            print(f"\nRunning benchmark {run_number}/{RUNS_PER_PROMPT} ...")
            result = send_request(prompt)
            
            record = {
                "timestamp": datetime.now(timezone.utc).isoformat(), 
                "prompt_id": prompt_id,
                "category": category,
                "run_number": run_number,
                "model": result['model'],
                "success": result["success"],
                "latency_ms": result['latency_ms'],
                "prompt_tokens": result['prompt_tokens'],
                "completion_tokens": result['completion_tokens'],
                "total_tokens": ((result['prompt_tokens'] or 0) + (result['completion_tokens'] or 0) if result['success'] else None),
                "response": result['response'],
                "error": result.get("error", "")
                      }
            all_results.append(record)
            
            if result['success']:
                print(f"Latency: {result['latency_ms']} ms")
                print(f"Prompt tokens: {result['prompt_tokens']}")
                print(f"Completion tokens: {result['completion_tokens']}")
            else:
                print("Request Failed: ", result['error'])
                
    return all_results

  
# save results in csv 

def save_results(results):
    if not results:
        print("No benchmark results available.")
        return None
    filename = ("benchmark_" + datetime.now().strftime("%Y%m%d_%H%M%S")+".csv")
    output_path = RESULTS_DIR / filename
    
    with open (output_path, "w", newline="", encoding='utf-8') as file: 
        writer = csv.DictWriter(file, fieldnames = results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    
    print("\nResults saved to:", output_path)
    
    return output_path


# generate performance summary 

def generate_summary(results):
    successful = [ result for result in results if result['success']]
    failed = [result for result in results if not result['success']]
    print("\n"+"="*55)
    print("BENCHMARK SUMMARY")
    print("="*55)
    print("Total requests:", len(results))
    print("Successful requests: ", len(successful))
    print("Failed requestes: ", len(failed))
    
    if not successful: 
        print("No successful requestes to summarise.")
        return 
    
    latencies = [result['latency_ms'] for result in successful]
    average_latency = sum(latencies)/len(latencies)
    print(f"Average latency: {average_latency:.2f} ms")
    print(f"Minimum latency:  {min(latencies):.2f}  ms")    
    print(f"Maximum latency: {max(latencies):.2f}  ms")
    
    print("\nCATEGORY-WISE PERFORMANCE")
    categories = sorted({result['category'] for result in successful})
    
    for category in categories:
        category_results = [ result for result in successful if result['category']==category]
        category_latencies = [result['latency_ms'] for result in category_results]
        avg = (sum(category_latencies) / len(category_latencies))
        print(f"{category}: {avg:.2f} ms"
              f"({len(category_results)} successful runs)")
        

# main execution 
if __name__ == "__main__":
    print("Starting LLM Intelligence Hub Benchmarking")
    print("Model endpoint: ", API_URL)
    print("Runs per prompt: ", RUNS_PER_PROMPT)
    print("Warmup runs per prompt: ", WARMUP_RUNS)
    results = run_benchmark()
    save_results(results)
    generate_summary(results)
    
    print("\nBenchmark execution completed.")
        