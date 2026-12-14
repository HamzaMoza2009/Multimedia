const nav = document.getElementById("example-nav");
const sourceImage = document.getElementById("source-image");
const outputImage = document.getElementById("output-image");
const outputPlaceholder = document.getElementById("output-placeholder");
const runButton = document.getElementById("run-button");
const copyButton = document.getElementById("copy-button");
const runStatus = document.getElementById("run-status");

let examples = [];
let activeExample = null;

function setStatus(message, state = "") {
    runStatus.textContent = message;
    runStatus.dataset.state = state;
}

function renderNavigation() {
    nav.replaceChildren();
    examples.forEach((example) => {
        const button = document.createElement("button");
        button.className = "nav-item";
        button.type = "button";
        button.dataset.exampleId = example.id;
        button.setAttribute("aria-current", example.id === activeExample?.id ? "page" : "false");

        const number = document.createElement("span");
        number.className = "nav-number";
        number.textContent = example.number;
        const title = document.createElement("span");
        title.className = "nav-title";
        title.textContent = example.title;
        button.append(number, title);
        button.addEventListener("click", () => selectExample(example));
        nav.append(button);
    });
}

function selectExample(example) {
    activeExample = example;
    document.getElementById("lesson-title").textContent = example.title;
    document.getElementById("lesson-description").textContent = example.description;
    document.getElementById("lesson-category").textContent = `IMAGE PROCESSING / ${example.category}`;
    document.getElementById("lesson-number").textContent = example.number;
    document.getElementById("breadcrumb-title").textContent = example.title.toUpperCase();
    document.getElementById("lesson-concept").textContent = example.concept;
    document.getElementById("example-code").textContent = example.code;
    sourceImage.src = `/api/source/${example.id}`;
    sourceImage.alt = `Input image for ${example.title}`;
    outputImage.removeAttribute("src");
    outputImage.hidden = true;
    outputPlaceholder.hidden = false;
    document.getElementById("input-size").textContent = `${example.category} / INPUT`;
    document.getElementById("output-size").textContent = "RUN TO PROCESS";
    setStatus("Select Run example to process this image.");
    renderNavigation();
}

async function runExample() {
    if (!activeExample) return;
    runButton.disabled = true;
    runButton.textContent = "Running...";
    setStatus("Processing image with OpenCV...");
    try {
        const response = await fetch(`/api/run/${activeExample.id}`, { method: "POST" });
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.error || "The example could not run.");
        outputImage.src = `data:image/png;base64,${payload.image}`;
        outputImage.hidden = false;
        outputPlaceholder.hidden = true;
        document.getElementById("output-size").textContent = "PROCESSED OUTPUT";
        setStatus("Run complete. Choose another example or copy its code.", "success");
    } catch (error) {
        setStatus(error.message, "error");
    } finally {
        runButton.disabled = false;
        runButton.innerHTML = '<span class="play-symbol" aria-hidden="true"></span>Run example';
    }
}

async function copyCode() {
    if (!activeExample) return;
    try {
        await navigator.clipboard.writeText(activeExample.code);
        copyButton.textContent = "Copied";
        window.setTimeout(() => { copyButton.textContent = "Copy code"; }, 1400);
    } catch {
        setStatus("Clipboard access was blocked by the browser.", "error");
    }
}

runButton.addEventListener("click", runExample);
copyButton.addEventListener("click", copyCode);

async function initialize() {
    try {
        const response = await fetch("/api/examples");
        if (!response.ok) throw new Error("Could not load the examples.");
        examples = await response.json();
        if (examples.length === 0) throw new Error("No examples are available.");
        selectExample(examples[0]);
    } catch (error) {
        document.getElementById("lesson-title").textContent = "Lab unavailable";
        setStatus(error.message, "error");
    }
}

initialize();
