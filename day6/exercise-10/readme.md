```bash

minikube start
minikube image load ollama/ollama:0.12.6

kubectl apply -k k8s/ai
kubectl -n ai rollout status deploy/ollama
kubectl -n ai port-forward svc/ollama 11434:11434
kubectl -n ai rollout status deploy/ollama

```


Je remarque que lorsque la ram n'est plus suffisante le readiness probe est toujours fonctionnel : 

```bash
curl -s localhost:11434/api/tags | jq .
{
  "models": [
    {
      "name": "all-minilm:latest",
      "model": "all-minilm:latest",
      "modified_at": "2026-11-30T19:35:09.925617352Z",
      "size": 45960996,
      "digest": "1b226e2802dbb772b5fc32a58f103ca1804ef7501331012de126ab22f67475ef",
      "details": {
        "parent_model": "",
        "format": "gguf",
        "family": "bert",
        "families": [
          "bert"
        ],
        "parameter_size": "23M",
        "quantization_level": "F16"
      }
    },
    {
      "name": "qwen2.5:0.5b",
      "model": "qwen2.5:0.5b",
      "modified_at": "2026-11-30T19:35:02.977502249Z",
      "size": 397821319,
      "digest": "a8b0c51577010a279d933d14c2a8ab4b268079d44c5c8830c0a93900f1827c67",
      "details": {
        "parent_model": "",
        "format": "gguf",
        "family": "qwen2",
        "families": [
          "qwen2"
        ],
        "parameter_size": "494.03M",
        "quantization_level": "Q4_K_M"
      }
    }
  ]
}
evan@desktop-evan:~$ curl -s localhost:11434/v1/chat/completions -d '{
  "model": "qwen2.5:0.5b",
  "messages": [{"role": "user", "content": "Bonjour, qui es-tu ?"}]
}' | jq
evan@desktop-evan:~$ curl -s localhost:11434/v1/chat/completions -d '{
  "model": "qwen2.5:0.5b",
  "messages": [{"role": "user", "content": "Bonjour, qui es-tu ?"}]
}' -v
* Host localhost:11434 was resolved.
* IPv6: ::1
* IPv4: 127.0.0.1
*   Trying [::1]:11434...
* Connected to localhost (::1) port 11434
* using HTTP/1.x
> POST /v1/chat/completions HTTP/1.1
> Host: localhost:11434
> User-Agent: curl/8.14.1
> Accept: */*
> Content-Length: 98
> Content-Type: application/x-www-form-urlencoded
> 
* upload completely sent off: 98 bytes
* Empty reply from server
* shutting down connection #0

```