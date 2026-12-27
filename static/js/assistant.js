document.addEventListener("DOMContentLoaded", () => {

    const $ = id => document.getElementById(id);

    const form = $("assistant-form");
    const question = $("assistant-question");
    const messages = $("chat-messages");

    const sendButton = $("send-btn");
    const clearButton = $("clear-chat");

    const useAI = $("assistant-use-ai");
    const consent = $("assistant-consent");
    const consentPanel = $("assistant-consent-panel");

    const status = $("assistant-status");


    // Temporary conversation memory

    let conversationHistory = [];


    function addMessage(text, sender, method = "") {

        const message = document.createElement("div");

        message.className = sender === "user"
            ? "chat-message user-message"
            : "chat-message bot-message";


        const avatar = document.createElement("div");

        avatar.className = "chat-avatar";

        avatar.textContent =
            sender === "user" ? "U" : "◎";


        const content = document.createElement("div");

        content.className = "message-content";


        const name = document.createElement("strong");

        name.textContent =
            sender === "user" ? "You" : "ScamShield AI";


        const paragraph = document.createElement("p");

        paragraph.textContent = text;


        content.append(name, paragraph);


        if (method) {

            const label = document.createElement("small");

            label.className = "chat-method";

            label.textContent = method;

            content.appendChild(label);

        }


        message.append(avatar, content);

        messages.appendChild(message);

        messages.scrollTop = messages.scrollHeight;

        return message;

    }


    // AI mode

    function updateMode() {

        consentPanel.hidden = !useAI.checked;

        status.textContent = useAI.checked

            ? "Groq AI selected"

            : "Local guidance mode";

    }


    useAI.addEventListener("change", () => {

        consent.checked = false;

        updateMode();

    });


    // Suggested questions

    document.querySelectorAll(".suggestion-btn")
        .forEach(button => {

            button.addEventListener("click", () => {

                question.value =
                    button.textContent.trim();

                question.focus();

            });

        });


    // New conversation

    clearButton.addEventListener("click", () => {

        conversationHistory = [];

        messages.replaceChildren();

        question.value = "";

        consent.checked = false;

        updateMode();

        addMessage(

            "Hello! I'm ScamShield AI. How can I help "
            + "you with cybersecurity today?",

            "bot"

        );

    });


    // Enable or disable controls during requests

    function setLoading(active) {

        sendButton.disabled = active;

        clearButton.disabled = active;

        question.disabled = active;

        useAI.disabled = active;

        consent.disabled = active;

        document.querySelectorAll(".suggestion-btn")
            .forEach(button => {
                button.disabled = active;
            });

        sendButton.textContent = active

            ? "Thinking..."

            : "Send →";

    }


    // Send question

    form.addEventListener("submit", async event => {

        event.preventDefault();

        const text = question.value.trim();

        const aiRequested = useAI.checked;

        const consentGiven = consent.checked;


        if (!text) return;


        if (aiRequested && !consentGiven) {

            alert(

                "Please select the consent checkbox "
                + "to use online AI."

            );

            return;

        }


        addMessage(text, "user");

        question.value = "";

        setLoading(true);


        status.textContent = aiRequested

            ? "Thinking with Groq AI..."

            : "Checking local guidance...";


        const loading = addMessage(

            "Let me help you with that...",

            "bot"

        );


        try {

            const response = await fetch("/api/assistant", {

                method: "POST",

                headers: {

                    "Content-Type": "application/json"

                },

                body: JSON.stringify({

                    question: text,

                    history: aiRequested
                        ? conversationHistory.slice(-8)
                        : [],

                    use_ai: aiRequested,

                    consent: aiRequested && consentGiven

                })

            });


            loading.remove();


            if (response.status === 401) {

                window.location.href = "/login";

                return;

            }


            const data = await response.json();


            if (!response.ok) {

                addMessage(

                    data.error || "Unable to answer your question.",

                    "bot"

                );

                updateMode();

                return;

            }


            addMessage(

                data.answer,

                "bot",

                data.method

            );


            if (data.notice) {

                addMessage(data.notice, "bot");

            }


            // Keep the most recent four exchanges

            conversationHistory.push({

                role: "user",

                content: text

            });

            conversationHistory.push({

                role: "assistant",

                content: data.answer

            });

            conversationHistory =
                conversationHistory.slice(-8);


            status.textContent = data.method;


        } catch (error) {

            loading.remove();

            addMessage(

                "I'm having trouble connecting to the server. "
                + "Please try again in a moment.",

                "bot"

            );

            status.textContent = "Connection unavailable";

            console.error(error);


        } finally {

            setLoading(false);

            question.focus();

        }

    });


    // Groq selected, but consent is not granted automatically

    useAI.checked = true;

    consent.checked = false;

    updateMode();

});