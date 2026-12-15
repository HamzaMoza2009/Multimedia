const nav = document.getElementById("example-nav");
const sourceImage = document.getElementById("source-image");
const outputImage = document.getElementById("output-image");
const outputPlaceholder = document.getElementById("output-placeholder");
const runButton = document.getElementById("run-button");
const copyButton = document.getElementById("copy-button");
const runStatus = document.getElementById("run-status");
const examplesView = document.getElementById("examples-view");
const packagesView = document.getElementById("packages-view");
const exampleNav = document.getElementById("example-nav");
const examplesHeading = document.getElementById("examples-heading");
const imageGrid = document.querySelector(".image-grid");
const textGrid = document.getElementById("text-grid");
const textInput = document.getElementById("text-input");
const textInputLabel = document.getElementById("text-input-label");
const textOutput = document.getElementById("text-output");
const workbenchLabel = document.getElementById("workbench-label");
const runNote = document.getElementById("run-note");
const exampleSelect = document.getElementById("example-select");
const exampleSelectLabel = document.getElementById("example-select-label");
const sectionButtons = [...document.querySelectorAll(".section-nav-button")];

let examples = [];
let activeExample = null;

function setStatus(message, state = "") {
    runStatus.textContent = message;
    runStatus.dataset.state = state;
}

async function writeClipboard(text) {
    try {
        await navigator.clipboard.writeText(text);
        return;
    } catch {
        const field = document.createElement("textarea");
        field.value = text;
        field.setAttribute("readonly", "");
        field.style.position = "fixed";
        field.style.opacity = "0";
        document.body.append(field);
        field.select();
        const copied = document.execCommand("copy");
        field.remove();
        if (!copied) throw new Error("Clipboard access was blocked by the browser.");
    }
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
        title.textContent = example.short || example.title;
        button.append(number, title);
        button.addEventListener("click", () => selectExample(example));
        nav.append(button);
    });
}

function renderPackages() {
    const packageList = document.getElementById("packages-list");
    packageList.replaceChildren();
    const uniquePackages = new Map();
    examples.forEach((example) => {
        example.packages.forEach((packageInfo) => uniquePackages.set(packageInfo.name, packageInfo));
    });

    const commandsFor = (packageInfo) => [
        ["pip install", `pip install ${packageInfo.name}`],
        ["Upgrade with -U", `pip install -U ${packageInfo.name}`],
        ["Current Python", `python -m pip install ${packageInfo.name}`],
        ["Update current Python", `python -m pip install --upgrade ${packageInfo.name}`],
        ["Windows launcher", `py -m pip install ${packageInfo.name}`],
        ["Project .venv (PowerShell)", `& '.\\.venv\\Scripts\\python.exe' -m pip install ${packageInfo.name}`],
    ];

    uniquePackages.forEach((packageInfo) => {
        const card = document.createElement("article");
        card.className = "package-card";
        const summary = document.createElement("div");
        summary.className = "package-summary";
        const title = document.createElement("h2");
        title.textContent = packageInfo.name;
        const description = document.createElement("p");
        description.textContent = packageInfo.description;
        const importName = document.createElement("code");
        importName.className = "package-import";
        importName.textContent = `import ${packageInfo.import}`;
        summary.append(title, description, importName);

        const methods = document.createElement("div");
        methods.className = "package-methods";
        commandsFor(packageInfo).forEach(([label, command]) => {
            const row = document.createElement("div");
            row.className = "install-command";
            const content = document.createElement("div");
            content.className = "install-command-copy";
            const method = document.createElement("span");
            method.textContent = label;
            const code = document.createElement("code");
            code.textContent = command;
            content.append(method, code);
            const button = document.createElement("button");
            button.className = "copy-install-button";
            button.type = "button";
            button.textContent = "Copy";
            button.title = `Copy ${label} command for ${packageInfo.name}`;
            button.addEventListener("click", () => copyCommand(command, button));
            row.append(content, button);
            methods.append(row);
        });

        card.append(summary, methods);
        packageList.append(card);
    });
}

function selectView(viewName) {
    const showingPackages = viewName === "packages";
    examplesView.hidden = showingPackages;
    packagesView.hidden = !showingPackages;
    exampleNav.hidden = showingPackages;
    examplesHeading.hidden = showingPackages;
    exampleSelect.hidden = showingPackages;
    exampleSelectLabel.hidden = showingPackages;
    document.getElementById("breadcrumb-title").textContent = showingPackages
        ? "PACKAGES"
        : activeExample.title.toUpperCase();
    sectionButtons.forEach((button) => {
        const isActive = button.dataset.view === viewName;
        button.classList.toggle("is-active", isActive);
        button.setAttribute("aria-current", isActive ? "page" : "false");
    });
}

function selectExample(example) {
    activeExample = example;
    const isText = example.kind === "text";
    document.getElementById("lesson-title").textContent = example.title;
    document.getElementById("lesson-description").textContent = example.description;
    document.getElementById("lesson-category").textContent = `IMAGE PROCESSING / ${example.category}`;
    document.getElementById("lesson-number").textContent = example.number;
    document.getElementById("breadcrumb-title").textContent = example.title.toUpperCase();
    document.getElementById("lesson-concept").textContent = example.concept;
    document.getElementById("example-code").textContent = example.code;
    imageGrid.hidden = isText;
    textGrid.hidden = !isText;
    workbenchLabel.lastChild.textContent = isText ? " LIVE TEXT WORKBENCH" : " LIVE IMAGE WORKBENCH";
    if (isText) {
        textInputLabel.textContent = example.operation === "rle_encode" ? "PLAIN TEXT" : "ENCODED TEXT";
        textInput.textContent = example.sample;
        textOutput.textContent = "Run the example to see the result";
        textOutput.classList.add("is-placeholder");
    } else {
        sourceImage.src = `/api/source/${example.id}`;
        sourceImage.alt = `Input image for ${example.title}`;
        outputImage.removeAttribute("src");
        outputImage.hidden = true;
        outputPlaceholder.hidden = false;
        document.getElementById("input-size").textContent = `${example.category} / INPUT`;
        document.getElementById("output-size").textContent = "RUN TO PROCESS";
    }
    setStatus("Select Run example to process this example.");
    runNote.textContent = example.run_note || "";
    runNote.hidden = !example.run_note;
    if (exampleSelect && exampleSelect.value !== example.id) exampleSelect.value = example.id;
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
        if (payload.text) {
            textInput.textContent = payload.text.input;
            textOutput.textContent = payload.text.output;
            textOutput.classList.remove("is-placeholder");
            setStatus("Run complete. Choose another example or copy its code.", "success");
            return;
        }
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
        await writeClipboard(activeExample.code);
        copyButton.textContent = "Copied";
        window.setTimeout(() => { copyButton.textContent = "Copy code"; }, 1400);
    } catch {
        setStatus("Clipboard access was blocked by the browser.", "error");
    }
}

async function copyCommand(command, button) {
    try {
        await writeClipboard(command);
        button.textContent = "Copied";
        window.setTimeout(() => { button.textContent = "Copy"; }, 1400);
    } catch {
        setStatus("Clipboard access was blocked by the browser.", "error");
    }
}

runButton.addEventListener("click", runExample);
copyButton.addEventListener("click", copyCode);
sectionButtons.forEach((button) => {
    button.addEventListener("click", () => selectView(button.dataset.view));
});

const slideGroups = [
    ["Basics", ["bgr"]],
    ["Basic Drawing Algorithms", ["line", "circle", "scale_factor", "rotate_matrix", "clip_raw", "clip_window"]],
    ["Image Enhancement", ["median", "rotate", "resize", "translate", "brightness", "to_gray", "hue", "saturation", "value"]],
    ["Compression Algorithms", ["rle_encode", "rle_decode"]],
];

function buildSelectOptions(list) {
    const optionFor = (example) => {
        const option = document.createElement("option");
        option.value = example.id;
        option.textContent = `${example.number} · ${example.short || example.title}`;
        return option;
    };
    const grouped = new Set();
    const groups = slideGroups.map(([label, ids]) => {
        const group = document.createElement("optgroup");
        group.label = label;
        list.filter((example) => ids.includes(example.id)).forEach((example) => {
            grouped.add(example.id);
            group.append(optionFor(example));
        });
        return group;
    }).filter((group) => group.children.length > 0);
    const rest = list.filter((example) => !grouped.has(example.id));
    if (rest.length > 0) {
        const group = document.createElement("optgroup");
        group.label = "More examples";
        rest.forEach((example) => group.append(optionFor(example)));
        groups.push(group);
    }
    return groups;
}

async function initialize() {
    try {
        const response = await fetch("/api/examples");
        if (!response.ok) throw new Error("Could not load the examples.");
        examples = await response.json();
        if (examples.length === 0) throw new Error("No examples are available.");
        const count = document.querySelector("#examples-heading span");
        if (count) count.textContent = String(examples.length).padStart(2, "0");
        const selectCount = document.getElementById("example-select-count");
        if (selectCount) selectCount.textContent = `\u00b7 ${examples.length}`;
        renderPackages();
        exampleSelect.replaceChildren(...buildSelectOptions(examples));
        exampleSelect.addEventListener("change", () => {
            const chosen = examples.find((example) => example.id === exampleSelect.value);
            if (chosen) selectExample(chosen);
        });
        selectExample(examples[0]);
        selectView("examples");
    } catch (error) {
        document.getElementById("lesson-title").textContent = "Lab unavailable";
        setStatus(error.message, "error");
    }
}

initialize();
