import os
import sqlite3
from memori import Memori
from openai import OpenAI

def get_sqlite_connection():
    return sqlite3.connect("memori.db")

# Kết nối đến Ollama thay vì OpenAI
client = OpenAI(
    base_url="http://localhost:11434/v1",  # Ollama endpoint
    api_key="ollama"  # Ollama không cần API key thật, nhưng phải có giá trị
)

# Sử dụng Memori như bình thường
memori = Memori(conn=get_sqlite_connection).llm.register(client)
memori.attribution(entity_id="123456", process_id="ollama-test")
memori.config.storage.build()

# Chat với Ollama model
response = client.chat.completions.create(
    model="llama3",  # Hoặc model nào bạn đã pull
    messages=[
        {"role": "user", "content": "Tên tôi là Minh và tôi thích lập trình Python"}
    ]
)
print(response.choices[0].message.content)

memori.augmentation.wait()

# Test memory recall
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

memori = Memori(conn=get_sqlite_connection).llm.register(client)
memori.attribution(entity_id="123456", process_id="ollama-test")

print("🤖 Chatbot đã sẵn sàng! (Gõ 'goodbye' để thoát)\n")

# Chat loop
while True:
    # Nhận input từ user
    user_input = input("You: ").strip()

    # Kiểm tra điều kiện thoát
    if user_input.lower() in ['goodbye', 'bye', 'exit', 'quit', 'tạm biệt']:
        print("Agent: Tạm biệt! Hẹn gặp lại! 👋")
        break

    # Bỏ qua nếu input rỗng
    if not user_input:
        continue

    try:
        # Gửi message đến agent
        response = client.chat.completions.create(
            model="llama3",
            messages=[
                {"role": "user", "content": user_input}
            ]
        )

        # In response
        agent_response = response.choices[0].message.content
        print(f"Agent: {agent_response}\n")

        # Đợi Memori lưu thông tin (nếu cần)
        memori.augmentation.wait()  # Uncomment nếu muốn đợi sync

    except KeyboardInterrupt:
        print("\n\nAgent: Tạm biệt! 👋")
        break
    except Exception as e:
        print(f"❌ Lỗi: {e}\n")
        continue

print("\n💾 Đã lưu tất cả memories vào database.")


###
# sqlite3 memori.db
# sqlite> .tables
# memori_conversation          memori_predicate
# memori_conversation_message  memori_process
# memori_entity                memori_process_attribute
# memori_entity_fact           memori_schema_version
# memori_knowledge_graph       memori_session
# memori_object                memori_subject

# sqlite> SELECT * FROM memori_conversation;