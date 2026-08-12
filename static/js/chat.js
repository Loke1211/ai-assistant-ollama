const form = document.getElementById("chat-form");
const input = document.getElementById("message-input");
const messages = document.getElementById("messages");

let conversationId = window.ACTIVE_CONVERSATION || null;


function addMessage(sender, text) {

    const row = document.createElement("div");

    row.className = `message-row ${sender}`;

    const bubble = document.createElement("div");

    bubble.className = "message-bubble";

    bubble.textContent = text;

    row.appendChild(bubble);

    messages.appendChild(row);

    messages.scrollTop = messages.scrollHeight;

    return bubble;
}


function newChat() {

    location.href = "/chat";
}


form?.addEventListener("submit", async (event) => {

    event.preventDefault();

    const message = input.value.trim();

    if (!message) {
        return;
    }


    // Display user message.
    addMessage(
        "user",
        message
    );

    input.value = "";


    // Create empty assistant message.
    const assistantBubble = addMessage(
        "assistant",
        ""
    );


    try {

        const response = await fetch(
            "/api/chat",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    message: message,
                    conversation_id: conversationId
                })
            }
        );


        if (!response.ok) {

            const errorData = await response.json();

            assistantBubble.textContent =
                errorData.error ||
                "Something went wrong.";

            return;
        }


        const reader =
            response.body.getReader();

        const decoder =
            new TextDecoder();

        let buffer = "";


        while (true) {

            const {
                value,
                done
            } = await reader.read();


            if (done) {
                break;
            }


            buffer += decoder.decode(
                value,
                {
                    stream: true
                }
            );


            const lines =
                buffer.split("\n");


            buffer = lines.pop();


            for (const line of lines) {

                if (!line.trim()) {
                    continue;
                }


                try {

                    const data =
                        JSON.parse(line);


                    if (
                        data.type ===
                        "conversation"
                    ) {

                        conversationId =
                            data.conversation_id;
                    }


                    else if (
                        data.type ===
                        "chunk"
                    ) {

                        assistantBubble.textContent +=
                            data.content;

                        messages.scrollTop =
                            messages.scrollHeight;
                    }


                    else if (
                        data.type ===
                        "error"
                    ) {

                        assistantBubble.textContent =
                            data.error;
                    }


                    else if (
                        data.type ===
                        "done"
                    ) {

                        if (
                            !window.ACTIVE_CONVERSATION &&
                            conversationId
                        ) {

                            setTimeout(
                                () => {
                                    location.href =
                                        `/chat?conversation_id=${conversationId}`;
                                },
                                250
                            );
                        }
                    }

                } catch (error) {

                    console.error(
                        "Stream parsing error:",
                        error
                    );
                }
            }
        }

    } catch (error) {

        console.error(
            "Chat error:",
            error
        );

        assistantBubble.textContent =
            "Unable to connect to the chatbot server.";
    }
});