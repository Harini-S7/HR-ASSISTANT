
import ollama


def ask_qwen(question):

    response = ollama.chat(
        model="qwen2.5:1.5b",
        messages=[
            {
                "role": "user",
                "content": question
            }
        ]
    )

    return response["message"]["content"]


if __name__ == "__main__":

    answer = ask_qwen("What is Human Resource Management?")

    print("Qwen Response:")
    print(answer)
