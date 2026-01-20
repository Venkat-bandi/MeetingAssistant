"""
File: local_ai.py
100% FREE Local AI Handler - No API Keys Needed
"""
import subprocess
import json
import time
import random
import requests

class LocalAIHandler:
    def __init__(self, config_file="config.json"):
        print("🔧 Initializing Local AI Handler...")
        
        # Load config
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
        except:
            config = {}
        
        # AI settings
        self.ai_config = config.get('ai', {})
        self.use_ollama = self.ai_config.get('use_ollama', True)
        self.model = self.ai_config.get('model', 'llama2')
        
        # Check if Ollama is available
        self.ollama_available = self.check_ollama()
        
        if self.ollama_available:
            print(f"✅ Using Ollama with model: {self.model}")
        else:
            print("⚠️  Ollama not available. Using rule-based responses.")
            print("   Install Ollama for AI: https://ollama.com/")
        
        # Knowledge base for fallback
        self.knowledge_base = self.create_knowledge_base()
        
        # Conversation history
        self.conversation_history = []
        
        print("🤖 Local AI handler ready!")
    
    def check_ollama(self):
        """Check if Ollama is installed and model exists"""
        if not self.use_ollama:
            return False
        
        try:
            # Check if Ollama is installed
            result = subprocess.run(['ollama', '--version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode != 0:
                return False
            
            # Check if model is downloaded
            result = subprocess.run(['ollama', 'list'], 
                                  capture_output=True, text=True, timeout=5)
            return self.model in result.stdout or 'llama2' in result.stdout
            
        except:
            return False
    
    def get_response(self, question):
        """Get AI response - 100% free"""
        if self.ollama_available:
            return self.get_ollama_response(question)
        else:
            return self.get_rule_based_response(question), 0.5
    
    def get_ollama_response(self, question):
        """Get response from local Ollama AI"""
        try:
            # Prepare prompt
            system_prompt = self.ai_config.get('system_prompt', 
                "You are a helpful meeting assistant. Answer concisely in 1-2 sentences.")
            
            prompt = f"""{system_prompt}

Question: {question}

Answer:"""
            
            # Run Ollama
            cmd = ["ollama", "run", self.model, prompt]
            
            start_time = time.time()
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                response = result.stdout.strip()
                
                # Clean up the response
                lines = response.split('\n')
                if len(lines) > 1:
                    # Take the last line that seems like an answer
                    for line in reversed(lines):
                        if line.strip() and not line.startswith('Question:'):
                            response = line.strip()
                            break
                
                response_time = time.time() - start_time
                print(f"✅ Local AI response in {response_time:.2f}s")
                return response, response_time
            else:
                return "Error: Ollama failed", 0
                
        except subprocess.TimeoutExpired:
            return "Error: AI timeout (30s)", 0
        except Exception as e:
            return f"Error: {str(e)}", 0
    
    def get_rule_based_response(self, question):
        """Get response from rule-based knowledge base"""
        question_lower = question.lower()
        
        # Check for keywords in knowledge base
        for keyword, answer in self.knowledge_base.items():
            if keyword in question_lower:
                return answer
        
        # Check for common patterns
        patterns = {
            "what is": "That's an excellent question that we should explore in detail.",
            "how to": "The process involves several steps that we should discuss.",
            "can you": "Yes, I can help with that. Let me explain.",
            "should we": "That depends on several factors we need to consider.",
            "why does": "There are multiple reasons for this phenomenon.",
            "when will": "The timeline depends on various factors.",
            "where is": "The location is an important consideration.",
            "who is": "That person plays a key role in this context."
        }
        
        for pattern, answer in patterns.items():
            if pattern in question_lower:
                return answer
        
        # Default responses
        default_responses = [
            "That's a great question for our meeting discussion.",
            "Based on the context, I recommend we explore this further.",
            "This would be a good topic to address in detail.",
            "The answer involves several important considerations.",
            "Let me note this question for the team to discuss.",
            "I suggest we review the documentation on this topic.",
            "This is an important point that deserves attention.",
            "The solution depends on our specific requirements."
        ]
        
        return random.choice(default_responses)
    
    def create_knowledge_base(self):
        """Create a knowledge base of common questions"""
        return {
            "artificial intelligence": "AI is the simulation of human intelligence in machines that are programmed to think and learn like humans.",
            "machine learning": "Machine learning is a subset of AI that enables systems to learn and improve from experience without being explicitly programmed.",
            "deep learning": "Deep learning uses neural networks with multiple layers to analyze various factors of data, inspired by the human brain.",
            "neural network": "Neural networks are computing systems inspired by biological neural networks that constitute animal brains.",
            "natural language processing": "NLP is a branch of AI that helps computers understand, interpret, and manipulate human language.",
            "computer vision": "Computer vision enables computers to identify and process objects in images and videos similarly to human vision.",
            "data science": "Data science combines statistics, programming, and domain expertise to extract insights from data.",
            "big data": "Big data refers to extremely large datasets that may be analyzed computationally to reveal patterns and trends.",
            "cloud computing": "Cloud computing delivers computing services over the internet, offering faster innovation and flexible resources.",
            "cybersecurity": "Cybersecurity protects systems, networks, and programs from digital attacks that aim to access or destroy sensitive information.",
            "blockchain": "Blockchain is a distributed ledger technology that maintains a secure and decentralized record of transactions.",
            "internet of things": "IoT refers to the network of physical objects embedded with sensors and software to connect and exchange data.",
            "agile methodology": "Agile is an iterative approach to project management that helps teams deliver value to customers faster.",
            "scrum": "Scrum is an agile framework for managing complex projects through short development cycles called sprints.",
            "kanban": "Kanban is a visual workflow management method that helps optimize the flow of work through a system.",
            "devops": "DevOps combines software development and IT operations to shorten the development lifecycle and provide continuous delivery.",
            "api": "An API (Application Programming Interface) is a set of rules that allows different software applications to communicate.",
            "microservices": "Microservices architecture structures an application as a collection of loosely coupled services.",
            "docker": "Docker is a platform for developing, shipping, and running applications in containers.",
            "kubernetes": "Kubernetes is an open-source system for automating deployment, scaling, and management of containerized applications."
        }
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        print("🗑️  Conversation history cleared")

if __name__ == "__main__":
    print("🧪 Testing Local AI Handler...")
    handler = LocalAIHandler()
    
    test_questions = [
        "What is artificial intelligence?",
        "How does machine learning work?",
        "What time is it?"
    ]
    
    for question in test_questions:
        print(f"\nQ: {question}")
        answer, time_taken = handler.get_response(question)
        print(f"A: {answer}")
        print(f"Time: {time_taken:.2f}s")
    
    print("\n✅ Test complete!")