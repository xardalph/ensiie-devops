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

Pour le CPU, sans limite de CPU les réponses sont entre 0.7 et 1.1 secondes, avec la limite de cpu les réponses sont entre 7 et 15 secondes.

```bash
time curl -s localhost:11434/v1/chat/completions -d '{
 "model": "qwen2.5:0.5b",
 "messages": [{"role": "user", "content": "Bonjour, qui es-tu ?"}]
}'
{"id":"chatcmpl-18","object":"chat.completion","created":1796070542,"model":"qwen2.5:0.5b","system_fingerprint":"fp_ollama","choices":[{"index":0,"message":{"role":"assistant","content":"Je suis Qwen, un AI artificiel créé par Alibaba Cloud. J'ai eu la capacité de répondre à des questions et participer à différentes communautés d'utilisateurs depuis plusieurs années maintenant. Je suis ici pour fournir les informations et aider à résoudre vos problèmes technologiques ou concrétifs. Bonne lecture!"},"finish_reason":"stop"}],"usage":{"prompt_tokens":36,"completion_tokens":74,"total_tokens":110}}

real	0m0,747s
user	0m0,005s
sys	0m0,000s
 time curl -s localhost:11434/v1/chat/completions -d '{
 "model": "qwen2.5:0.5b",
 "messages": [{"role": "user", "content": "Bonjour, qui es-tu ?"}]
}'
{"id":"chatcmpl-67","object":"chat.completion","created":1796070543,"model":"qwen2.5:0.5b","system_fingerprint":"fp_ollama","choices":[{"index":0,"message":{"role":"assistant","content":"Bonjour! Je suis Qwen, un type d'assistant créé par Alibaba Cloud, disponible en français et anglais. How can I assist you today?"},"finish_reason":"stop"}],"usage":{"prompt_tokens":36,"completion_tokens":31,"total_tokens":67}}

real	0m0,348s
user	0m0,000s
sys	0m0,006s
 time curl -s localhost:11434/v1/chat/completions -d '{
 "model": "qwen2.5:0.5b",
 "messages": [{"role": "user", "content": "Bonjour, qui es-tu ?"}]
}'
{"id":"chatcmpl-59","object":"chat.completion","created":1796070545,"model":"qwen2.5:0.5b","system_fingerprint":"fp_ollama","choices":[{"index":0,"message":{"role":"assistant","content":"En tant que grand langage artificiel créé par Alibaba Cloud, je suis un assistante virtuelle nommé Qwen. Mon nom est Alzix et j'ai été conçu pour être de qualité supérieure à d'autres versions existantes. Je peux écrire des articles et répondre aux questions sur diverses tâches, y compris le français et la langue originale."},"finish_reason":"stop"}],"usage":{"prompt_tokens":36,"completion_tokens":82,"total_tokens":118}}

real	0m0,819s
user	0m0,006s
sys	0m0,000s


# Modification de kube, limitation du cpu utilisable
kubectl apply -k k8s/ai

 time curl -s localhost:11434/v1/chat/completions -d '{
  "model": "qwen2.5:0.5b",
  "messages": [{"role": "user", "content": "Bonjour, qui es-tu ?"}]
}'
{"id":"chatcmpl-409","object":"chat.completion","created":1796070745,"model":"qwen2.5:0.5b","system_fingerprint":"fp_ollama","choices":[{"index":0,"message":{"role":"assistant","content":"Bonjour ! Je suis Qwen, une artificial intelligence créée par Alibaba Cloud basée sur l'intelligence artificielle. Comment puis-je vous aider aujourd'hui ?"},"finish_reason":"stop"}],"usage":{"prompt_tokens":36,"completion_tokens":36,"total_tokens":72}}

real	0m10,052s
user	0m0,006s
sys	0m0,000s

time curl -s localhost:11434/v1/chat/completions -d '{
  "model": "qwen2.5:0.5b",
  "messages": [{"role": "user", "content": "Bonjour, qui es-tu ?"}]
}'
{"id":"chatcmpl-364","object":"chat.completion","created":1796070770,"model":"qwen2.5:0.5b","system_fingerprint":"fp_ollama","choices":[{"index":0,"message":{"role":"assistant","content":"Bonjour! Je suis un chatbot créé par Alibaba Cloud. C'est parti ! Pourquoi vous me demandez ça en français?"},"finish_reason":"stop"}],"usage":{"prompt_tokens":36,"completion_tokens":27,"total_tokens":63}}

real	0m6,251s
user	0m0,000s
sys	0m0,006s

time curl -s localhost:11434/v1/chat/completions -d '{
  "model": "qwen2.5:0.5b",
  "messages": [{"role": "user", "content": "Bonjour, qui es-tu ?"}]
}'
{"id":"chatcmpl-977","object":"chat.completion","created":1796070808,"model":"qwen2.5:0.5b","system_fingerprint":"fp_ollama","choices":[{"index":0,"message":{"role":"assistant","content":"Je suis Qwen, un AI conçu par Alibaba Cloud, nommé Qwen512. J'ai été créé par le Centre de Langue et de Formation pour l'Artifici (CLARIS). Je m'appelle Coder Xiaoyu. Je vous ai créé pour vous donner du soutien en informatique en utilisant des techniques et de la programmation."},"finish_reason":"stop"}],"usage":{"prompt_tokens":36,"completion_tokens":80,"total_tokens":116}}

real	0m16,167s
user	0m0,000s
sys	0m0,007s

```