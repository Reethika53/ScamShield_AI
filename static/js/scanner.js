document.addEventListener("DOMContentLoaded", () => {

    const $ = id => document.getElementById(id);

    const form = $("scanner-form");
    const content = $("scan-content");
    const useAI = $("use-ai");
    const consent = $("ai-consent");
    const results = $("scan-results");

    const samples = {

        message:
            "You have won a lottery. Claim your prize and share your OTP immediately.",

        sms:
            "Your bank account will be blocked. Update your KYC and share your OTP immediately.",

        email:
            "Urgent security alert. Verify your account at http://verify-account.example/login",

        url:
            "http://bank.example@verify-account.example/login"

    };


    function getType() {

        return form.querySelector(
            'input[name="input_type"]:checked'
        ).value;

    }


    function resetResult() {

        $("char-count").textContent =
            content.value.length + " / 5000";

        $("scanner-error").hidden = true;

        results.hidden = true;

        consent.checked = false;

        $("ai-engine-status").textContent =
            useAI.checked ? "Selected" : "Optional";

    }


    function showError(message) {

        $("scanner-error").textContent = message;

        $("scanner-error").hidden = false;

    }


    // Content changes

    content.addEventListener("input", resetResult);


    // Input type selection

    form.querySelectorAll(
        'input[name="input_type"]'
    ).forEach(input => {

        input.addEventListener("change", () => {

            content.placeholder = getType() === "url"
                ? "Enter a suspicious URL..."
                : "Paste suspicious content here...";

            resetResult();

        });

    });


    // Sample button

    $("sample-btn").addEventListener("click", () => {

        content.value = samples[getType()];

        resetResult();

    });


    // Clear button

    $("clear-btn").addEventListener("click", () => {

        content.value = "";

        resetResult();

        content.focus();

    });


    // AI settings

    useAI.addEventListener("change", () => {

        $("ai-consent-panel").hidden =
            !useAI.checked;

        resetResult();

    });


    // Render lists safely

    function showList(id, values, fallback) {

        const list = $(id);

        list.replaceChildren();

        const items = Array.isArray(values) && values.length
            ? values
            : [fallback];

        items.forEach(value => {

            const item = document.createElement("li");

            item.textContent = value;

            list.appendChild(item);

        });

    }


    // Render engine breakdown

    function renderEngines(engines) {

        const container = $("engine-results");

        container.replaceChildren();

        const names = {

            rule_engine: "Rule-Based Engine",

            ml_engine: "Machine Learning",

            url_engine: "URL Analyzer",

            ai_engine: "Groq AI"

        };

        Object.entries(engines || {}).forEach(
            ([key, value]) => {

                const entries = Array.isArray(value)
                    ? value
                    : [value];

                entries.forEach(engine => {

                    if (!engine) return;

                    const card =
                        document.createElement("div");

                    card.className =
                        "engine-result-card";

                    const heading =
                        document.createElement("h3");

                    heading.textContent = names[key] || key;

                    const score =
                        document.createElement("strong");

                    score.textContent =
                        engine.risk_score + "/100";

                    const status =
                        document.createElement("p");

                    status.textContent =
                        engine.risk_level ||
                        "Analysis completed";

                    card.append(heading, score, status);

                    container.appendChild(card);

                });

            }
        );

    }


    // Render results

    function renderResults(result, aiRequested) {

        const score = Math.max(
            0,
            Math.min(100, Number(result.risk_score) || 0)
        );

        const colors = {

            Critical: "#ef4444",

            High: "#fb923c",

            Medium: "#fbbf24",

            Low: "#34d399"

        };

        const color =
            colors[result.risk_level] || "#94a3b8";

        $("risk-gauge").style.setProperty(
            "--risk-score",
            score + "%"
        );

        $("risk-gauge").style.setProperty(
            "--risk-color",
            color
        );

        $("result-score").textContent = score;

        $("result-risk").textContent =
            result.risk_level + " Risk";

        $("result-risk").style.color = color;

        $("result-fraud-type").textContent =
            result.fraud_type;

        $("result-method").textContent =
            result.analysis_method;

        $("result-explanation").textContent =
            result.explanation;

        $("result-scan-id").textContent =
            "Scan #" + result.scan_id;

        $("saved-report-link").href =
            "/results/" + encodeURIComponent(result.scan_id);


        showList(

            "warning-list",

            result.warning_signs,

            "No specific warning signs detected. Remain cautious."

        );


        showList(

            "recommendation-list",

            result.recommendations,

            "Verify the sender independently."

        );


        renderEngines(result.engine_results);


        $("ai-engine-status").textContent =
            result.engine_results?.ai_engine
                ? "Completed"
                : aiRequested
                    ? "Unavailable"
                    : "Optional";


        const unavailable =
            result.unavailable_engines || [];

        $("engine-unavailable").hidden =
            unavailable.length === 0;

        $("engine-unavailable").textContent =
            "Unavailable engines: " +
            unavailable.join(", ");


        results.hidden = false;

        results.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    }


    // Analyze button

    form.addEventListener("submit", async event => {

        event.preventDefault();

        const text = content.value.trim();

        const aiRequested = useAI.checked;

        const consentGiven = consent.checked;

        const inputType = getType();

        $("scanner-error").hidden = true;

        results.hidden = true;


        if (!text) {

            showError("Please enter suspicious content.");

            return;

        }


        if (aiRequested && !consentGiven) {

            showError("Please provide consent for Groq AI.");

            return;

        }


        const controls = form.querySelectorAll(
            "input, textarea, button"
        );

        controls.forEach(control => {
            control.disabled = true;
        });

        $("scanner-loading").hidden = false;

        $("scan-btn").textContent = "Analyzing...";


        try {

            const response = await fetch("/api/scan", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({

                    content: text,

                    input_type: inputType,

                    use_ai: aiRequested,

                    ai_consent: aiRequested && consentGiven

                })

            });


            if (response.status === 401) {

                window.location.href = "/login";

                return;

            }


            const data = await response.json();


            if (!response.ok) {

                showError(
                    data.error || "Analysis failed."
                );

                return;

            }


            if (!data.result) {

                showError("Invalid scanner response.");

                return;

            }


            renderResults(data.result, aiRequested);


        } catch (error) {

            showError(
                "Unable to complete analysis. Check the server."
            );

            console.error(error);


        } finally {

            controls.forEach(control => {
                control.disabled = false;
            });

            $("scanner-loading").hidden = true;

            $("scan-btn").textContent = "Analyze Threat →";

            consent.checked = false;

        }

    });


    useAI.checked = false;

    $("ai-consent-panel").hidden = true;

    resetResult();

});