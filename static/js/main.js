// ==========================================
// COPY AI RESPONSE
// ==========================================

const copyButtons = document.querySelectorAll(
    "#copyResponse, #copyDetailResponse"
);

copyButtons.forEach(function (copyButton) {

    copyButton.addEventListener("click", async function () {

        const response = document.querySelector(
            "#assistantResult .result-content, #chatResponse"
        );

        if (!response) return;

        try {

            await navigator.clipboard.writeText(response.innerText);

            copyButton.textContent = "Copied!";

            setTimeout(function () {
                copyButton.textContent = "Copy Response";
            }, 2000);

        } catch (error) {

            console.error("Copy failed:", error);

            copyButton.textContent = "Copy unavailable";

        }

    });

});


// ==========================================
// AI ACTION SELECTION
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    const actionOptions = document.querySelectorAll(".action-option");

    const actionRadios = document.querySelectorAll(
        'input[name="action"]'
    );

    function updateSelectedAction() {

        actionOptions.forEach(function (option) {

            const radio = option.querySelector(
                'input[name="action"]'
            );

            if (!radio) return;

            option.classList.toggle(
                "selected",
                radio.checked
            );

        });

    }

    // Update selection when radio changes
    actionRadios.forEach(function (radio) {

        radio.addEventListener("change", updateSelectedAction);

    });

    // Set correct initial selection
    updateSelectedAction();

});

// ==========================================
// SMOOTH SCROLL TO AI ANSWER
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    const resultContent = document.querySelector(
        "#assistantResult .result-content"
    );

    if (!resultContent) {
        return;
    }

    // Wait for the browser to finish rendering
    requestAnimationFrame(function () {

        const elementPosition =
            resultContent.getBoundingClientRect().top +
            window.scrollY;

        const offset = 25;

        window.scrollTo({
            top: elementPosition - offset,
            behavior: "smooth"
        });

    });

});
