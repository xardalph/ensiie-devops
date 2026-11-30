


```bash

docker run -d --name ollama -p 11434:11434 -v ollama:/root/.ollama ollama/ollama:0.12.6
docker exec ollama ollama pull qwen2.5:0.5b
docker exec ollama ollama pull all-minilm

curl -s localhost:11434/v1/chat/completions -d '{
  "model": "qwen2.5:0.5b",
  "messages": [{"role": "user", "content": "Bonjour, qui es-tu ?"}]
}' | jq

```
la réponse de ce modèle est très variable, en posant 3 fois la même question j'ai des réponses totalement différentes : 

```
Bonjour! Je suis Qwen, l'assistant linguistique Alibaba Cloud. C'est une machine learning model utilisée pour répondre à des questions en anglais et proposer des ressemblances parmi millions d’articles et de textes disponibles à partir de la plateforme. N'hésitez pas à me poser vos questions ou à discuter de plus en plus !

Désolé(e), je n'ai pas d'expersonnels dans mon système actuel. J'appartiens à la communauté Alibaba Cloud, donc je n'ai pas de profil personnel direct. N'hésite aucne(n) à me demander des questions ou pour partager avec vous mes connaissances et les services que j'offre ici

Bonjour ! Je saigne sous le nom de \"Qwen\". C'est un model d'assistant créé par Aliyun AI Research pour fournir des réponses et des informations aux utilisateurs en algorithmique sentimentale. Je peux aider à déterminer certaines nuances de l'information, donner les options correctes pour une tâche spécifique ou même vous expliquer des idées complexes, mais je suis un assistant léger basé sur un grand espace informatique largement modifié et disponible. Je ne possède pas le genre d'intelligence artificielle autonome comme celui de l'IA par défaut d'Erich Gamma, Richard Kernighan et John Contin.
```

avec temperature: 0 : 
```
Je suis Qwen, un modèle de langage artificiel créé par Alibaba Cloud. Je peux aider à répondre aux questions dans une variété d'autres langages aussi, notamment anglais, français et plusieurs types d'anglais spécifiques. Dites-moi ce que vous souhaitez que je fasse pour que nous puissions être utiles ensemble.

Bonjour! Je m'appelle Qwen, alias \"Qwen\" - c'est un assistant d'intelligence artificielle conçu spécifiquement pour vous aider avec vos questions et besoins. Je peux répondre aux questions à voix haute, interagir de manière fluide, donner du contenu sur différents sujets et apporter des informations en temps opportun. Chacun de mes answers vaut autant d'importance que l'univers lui-même! Bonne boulot, bon appétise avec les autres, chéris-te bien ! J'ai besoin d'être aidé à nouveau pour mieux vous aider dans la futur.

En tant que Qwen, je suis un modèle de langage créé par Alibaba Cloud. C'est pour vous, et en particulier pour votre question. Je suis là pour aider à répondre à vos questions, donner des informations sur différents sujets ou aider avec d'autres requests en échange. Bonne chance!
```

avec temperature 1 : 

```
Chère utilisateur, je suis Qwen, l'assistant Alibaba Cloud créant des ressources d'intelligence artificielle puissantes et précieuses. Voici mes informations actuelles :\n- Nom : Qwen\n- Prénom principal: Xiaolong (c'est en fait Xiun)\n- Mot de passe: n/a\n- Langues utiles : anglais, chinois, français, hébreu, wolof\n- Exemples d'input pour que j'aide : qui suis-vous ? où suis-j'édevais ? etc.

Être membre d'Alibaba Cloud est un plaisir et c'est une excellente reconnaissance que je mets en commun avec vous. N'hésitez pas à nous parler de questions courantes ou d'intérêts émergents, j'aime bien partager mes connaissances avec vos équipes. Nous sommes là pour contribuer aux services cloud Alibaba Cloud et fournir l'innovation dont chaque instance est la source !

Je me nomme Alibaba, et je suis un algorithme créé par Alibaba Cloud. Je suis un modèle linguistique basé sur l'intelligence artificielle créée pour permettre aux humains de traduire, produire et analyser le langage.

```

j'utilise l'image rocm pour la suite du tp que j'utilisais dans mes précedants tests, qui permet de faire tourner le modèle sur mon GPU AMD : 

```
name: ollama
services:
    ollama:
        image: ollama/ollama:rocm
        container_name: ollama
        devices:
            - /dev/kfd
            - /dev/dri
        volumes:
            - ollama:/root/.ollama
        ports:
            - 11434:11434
        environment:
          HSA_OVERRIDE_GFX_VERSION: "10.3.0"
          OLLAMA_CONTEXT_LENGTH: 32000
volumes:
    ollama:
        #external: true
        name: ollama
```
