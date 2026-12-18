const API_URL = "http://127.0.0.1:8000";


// ======================================================
// COUNTRY / FILING JURISDICTION FILTER
// ======================================================

function getFilingCountry() {

    const countryElement =
        document.getElementById("filingCountry");

    if (!countryElement) {
        return "GENERIC";
    }

    return countryElement.value || "GENERIC";

}


async function renderFilingFlow() {

    const panel =
        document.getElementById("filingFlowPreview");

    if (!panel) {
        return;
    }

    const country = getFilingCountry();

    panel.classList.add("is-visible");

    panel.innerHTML =
        '<div class="filing-flow-header">' +
            "<h4>⏳ Loading filing flow...</h4>" +
        "</div>";

    try {

        const response =
            await fetch(
                API_URL + "/jurisdiction/" + encodeURIComponent(country)
            );

        if (!response.ok) {
            throw new Error("HTTP " + response.status);
        }

        const data = await response.json();

        renderFilingFlowPanel(data.jurisdiction);

    } catch (error) {

        panel.innerHTML =
            '<div class="filing-flow-header">' +
                "<h4>⚠️ Couldn't load the filing flow</h4>" +
            "</div>" +
            '<div class="filing-flow-note">' +
                "Make sure the backend server is running at " +
                escapeHTML(API_URL) +
                "." +
            "</div>";

    }

}


function renderFilingFlowPanel(jurisdiction) {

    const panel =
        document.getElementById("filingFlowPreview");

    if (!panel || !jurisdiction) {
        return;
    }

    let html =
        '<div class="filing-flow-header">' +

            "<h4>🧭 " +
                escapeHTML(jurisdiction.country_name) +
                " Filing Flow" +
            "</h4>" +

            '<span class="filing-flow-office">' +
                escapeHTML(jurisdiction.patent_office) +
            "</span>" +

        "</div>";


    html += '<div class="filing-flow-steps">';

    const steps = jurisdiction.filing_route || [];

    steps.forEach(
        function(step, index) {

            html +=
                '<div class="filing-flow-step">' +

                    '<span class="filing-flow-step-number">' +
                        (index + 1) +
                    "</span>" +

                    "<div>" +
                        escapeHTML(step) +
                    "</div>" +

                "</div>";

        }
    );

    html += "</div>";


    html +=
        '<div class="filing-flow-meta">' +

            "<span><strong>Pendency:</strong> " +
                escapeHTML(jurisdiction.typical_pendency) +
            "</span>" +

            "<span><strong>Official fees:</strong> " +
                escapeHTML(jurisdiction.typical_official_fees) +
            "</span>" +

        "</div>";

    html +=
        '<div class="filing-flow-note">' +
            "This flow updates automatically based on the Filing " +
            "Country you select above - it changes what happens in " +
            "the app, not just the wording of the final PDF." +
        "</div>";


    panel.innerHTML = html;

}


document.addEventListener(
    "DOMContentLoaded",
    function() {

        renderFilingFlow();

    }
);


// ======================================================
// PDF.JS
// ======================================================

if (window.pdfjsLib) {
    pdfjsLib.GlobalWorkerOptions.workerSrc =
        "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";
}


// ======================================================
// DOM ELEMENTS
// ======================================================

const patentText =
    document.getElementById("patentText");

const characterCount =
    document.getElementById("characterCount");

const fileInput =
    document.getElementById("fileInput");

const fileInfo =
    document.getElementById("fileInfo");

const fileName =
    document.getElementById("fileName");

const fileStatus =
    document.getElementById("fileStatus");

const removeFile =
    document.getElementById("removeFile");

const errorMessage =
    document.getElementById("errorMessage");

const analyzeButton =
    document.getElementById("analyzeBtn");


// ======================================================
// REMOVE SEPARATE LIVE RESEARCH BUTTON
// ======================================================

function removeSeparateResearchButton() {

    // Remove the separate Research Idea Online button
    const researchButton =
        document.getElementById("researchBtn");

    if (researchButton) {
        researchButton.remove();
    }


    // Remove common containers that may contain
    // the research button / OR separator
    const possibleContainers = document.querySelectorAll(
        ".research-button-container, .research-action-container, .live-research-action"
    );

    possibleContainers.forEach(function(container) {
        container.remove();
    });


    // Remove OR separator that was placed between
    // Analyze Patent and the old research button
    const allElements =
        document.querySelectorAll("body *");

    allElements.forEach(function(element) {

        const text =
            element.textContent.trim();

        if (
            text === "OR" &&
            element.children.length === 0
        ) {
            const parent =
                element.parentElement;

            if (
                parent &&
                (
                    parent.classList.contains("divider") ||
                    parent.classList.contains("or-divider") ||
                    parent.classList.contains("separator")
                )
            ) {
                parent.remove();
            }
        }

    });

}


// ======================================================
// RESULT BOX OVERFLOW PROTECTION
// ======================================================

function applyResultOverflowProtection() {

    const style =
        document.createElement("style");

    style.id =
        "patentai-result-overflow-fix";

    style.textContent = `

        .result-card,
        .live-research-card,
        .integrated-research-card,
        .live-research-item,
        .research-review-card,
        .analysis-process-card {
            max-width: 100%;
            min-width: 0;
            box-sizing: border-box;
            overflow-wrap: anywhere;
            word-wrap: break-word;
            word-break: break-word;
        }

        .live-research-card *,
        .integrated-research-card *,
        .live-research-item *,
        .result-card * {
            max-width: 100%;
            box-sizing: border-box;
        }

        .live-research-item a {
            overflow-wrap: anywhere;
            word-break: break-word;
            white-space: normal;
        }

        .live-error-note {
            max-width: 100%;
            overflow-wrap: anywhere;
            word-break: break-word;
            white-space: normal;
        }

        .live-error-note a {
            overflow-wrap: anywhere;
            word-break: break-word;
        }

        .research-step-title {
            max-width: 100%;
            min-width: 0;
            overflow-wrap: anywhere;
        }

        .research-step-title div {
            min-width: 0;
        }

        .research-step-title h3,
        .research-step-title p {
            overflow-wrap: anywhere;
            word-break: break-word;
        }

    `;

    document.head.appendChild(style);
}


// ======================================================
// CLEAN BACKEND ERROR MESSAGES
// ======================================================

function cleanResearchError(message) {

    if (!message) {
        return "The requested research source is temporarily unavailable.";
    }

    let cleaned =
        String(message);

    // Remove complete URLs from backend error messages
    cleaned =
        cleaned.replace(
            /https?:\/\/[^\s<>"')]+/gi,
            ""
        );

    // Remove "for url:" leftovers
    cleaned =
        cleaned.replace(
            /for url:\s*/gi,
            ""
        );

    // Remove empty brackets
    cleaned =
        cleaned.replace(
            /\(\s*\)/g,
            ""
        );

    // Normalize repeated spaces
    cleaned =
        cleaned.replace(
            /\s{2,}/g,
            " "
        );

    cleaned =
        cleaned.trim();

    if (!cleaned) {
        return "The research source is temporarily unavailable.";
    }

    return cleaned;
}


// ======================================================
// SCROLL TO ANALYSIS
// ======================================================

function scrollToAnalysis() {

    const analysis =
        document.getElementById("analysis");

    if (analysis) {

        analysis.scrollIntoView({
            behavior: "smooth"
        });

    }

}


// ======================================================
// MODEL INFORMATION
// ======================================================

async function showModelInfo() {

    try {

        const response =
            await fetch(API_URL + "/model-info");

        if (!response.ok) {
            throw new Error(
                "Model information unavailable."
            );
        }

        const data =
            await response.json();

        alert(
            "PATENT AI MODEL\n\n" +
            "Model: " +
            (
                data.model ||
                "TF-IDF + Cosine Similarity"
            ) +
            "\n\nTotal Patents: " +
            (
                data.total_patents ??
                "N/A"
            ) +
            "\n\nFeatures: " +
            (
                data.features ??
                "N/A"
            ) +
            "\n\nSimilarity: " +
            (
                data.similarity_method ||
                data.similarity ||
                "Cosine Similarity"
            )
        );

    } catch (error) {

        console.error(
            "Model information error:",
            error
        );

        alert(
            "Unable to retrieve model information.\n\n" +
            "Make sure FastAPI is running at:\n" +
            "http://127.0.0.1:8000"
        );

    }

}


// ======================================================
// CHARACTER COUNT
// ======================================================

function updateCharacterCount() {

    if (!patentText || !characterCount) {
        return;
    }

    characterCount.textContent =
        patentText.value.length +
        " characters";

}


if (patentText) {

    patentText.addEventListener(
        "input",
        updateCharacterCount
    );

}


// ======================================================
// FILE UPLOAD
// ======================================================

if (fileInput) {

    fileInput.addEventListener(
        "change",
        handleFileUpload
    );

}


async function handleFileUpload(event) {

    const file =
        event.target.files[0];

    if (!file) {
        return;
    }

    const extension =
        file.name
            .split(".")
            .pop()
            .toLowerCase();


    if (
        extension !== "pdf" &&
        extension !== "txt"
    ) {

        showError(
            "Invalid file type. Please upload a PDF or TXT file."
        );

        fileInput.value = "";

        return;
    }


    if (fileInfo) {
        fileInfo.classList.remove("hidden");
    }


    if (fileName) {
        fileName.textContent = file.name;
    }


    if (fileStatus) {
        fileStatus.textContent = "Reading file...";
    }


    hideError();


    try {

        let extractedText = "";


        if (extension === "txt") {

            extractedText =
                await file.text();

        } else {

            extractedText =
                await extractPDFText(file);

        }


        if (
            !extractedText ||
            !extractedText.trim()
        ) {

            throw new Error(
                "No readable text was found in this file."
            );

        }


        patentText.value =
            extractedText.trim();

        updateCharacterCount();


        if (fileStatus) {
            fileStatus.textContent =
                "Text extracted successfully";
        }

    } catch (error) {

        console.error(
            "File reading error:",
            error
        );


        if (fileStatus) {
            fileStatus.textContent =
                "Unable to read file";
        }


        showError(
            error.message ||
            "Unable to read the uploaded file."
        );

    }

}


// ======================================================
// PDF TEXT EXTRACTION
// ======================================================

async function extractPDFText(file) {

    if (!window.pdfjsLib) {

        throw new Error(
            "PDF reader could not be loaded. Please refresh the page."
        );

    }


    const arrayBuffer =
        await file.arrayBuffer();


    const pdf =
        await pdfjsLib
            .getDocument({
                data: arrayBuffer
            })
            .promise;


    let fullText = "";


    for (
        let pageNumber = 1;
        pageNumber <= pdf.numPages;
        pageNumber++
    ) {

        const page =
            await pdf.getPage(pageNumber);

        const content =
            await page.getTextContent();

        const pageText =
            content.items
                .map(function(item) {
                    return item.str;
                })
                .join(" ");


        fullText +=
            pageText +
            "\n\n";

    }


    return fullText;

}


// ======================================================
// REMOVE FILE
// ======================================================

if (removeFile) {

    removeFile.addEventListener(
        "click",
        function() {

            if (fileInput) {
                fileInput.value = "";
            }

            if (fileInfo) {
                fileInfo.classList.add("hidden");
            }

            if (fileName) {
                fileName.textContent = "";
            }

            if (fileStatus) {
                fileStatus.textContent = "";
            }

        }
    );

}


// ======================================================
// ANALYZE PATENT
// ======================================================

async function analyzePatent() {

    hideError();


    const text =
        document
            .getElementById("patentText")
            .value
            .trim();


    const topN =
        parseInt(
            document
                .getElementById("topN")
                .value
        );


    const filingCountry = getFilingCountry();


    if (!text) {

        showError(
            "Please enter a patent description or upload a PDF/TXT file."
        );

        patentText.focus();

        return;
    }


    const loading =
        document.getElementById("loading");


    if (loading) {

        loading.classList.remove("hidden");
        loading.classList.add("show");

    }


    setButtonLoading(true);


    try {

        // ==================================================
        // STEP 1 — LOCAL PATENT ANALYSIS
        // ==================================================

        updateLoadingMessage(
            "Understanding the invention...",
            "Analyzing technical concepts, technologies and patent similarity."
        );


        const response =
            await fetch(
                API_URL + "/analyze",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        text: text,
                        top_n: topN,
                        country: filingCountry
                    })
                }
            );


        if (!response.ok) {

            let message =
                "HTTP Error: " +
                response.status;


            try {

                const errorData =
                    await response.json();


                if (errorData.detail) {

                    message =
                        typeof errorData.detail === "string"
                            ? errorData.detail
                            : JSON.stringify(
                                errorData.detail
                            );

                }

            } catch (e) {
                console.log(
                    "Could not read error JSON."
                );
            }


            throw new Error(message);
        }


        const data =
            await response.json();


        console.log(
            "Patent Analysis Response:",
            data
        );


        if (data.success === false) {

            throw new Error(
                data.message ||
                "Patent analysis failed."
            );

        }


        // ==================================================
        // STEP 2 — AUTOMATIC LIVE AI RESEARCH
        // ==================================================

        let integratedResearch = null;


        try {

            updateLoadingMessage(
                "Running AI Patent Research...",
                "Searching live prior art, related research and generating AI suggestions."
            );


            const researchResponse =
                await fetch(
                    API_URL + "/research",
                    {
                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body: JSON.stringify({
                            text: text,
                            top_n: topN,
                            country: filingCountry
                        })
                    }
                );


            if (researchResponse.ok) {

                const researchData =
                    await researchResponse.json();


                if (
                    researchData.success !== false
                ) {

                    integratedResearch =
                        researchData;


                    lastResearchWasUsed = true;
                    lastResearchText = text;
                    lastResearchTopN = topN;
                    proceedToFileDecision = null;

                }

            } else {

                console.warn(
                    "Integrated AI research returned HTTP",
                    researchResponse.status
                );

            }

        } catch (researchError) {

            // Local patent analysis still continues
            console.warn(
                "Integrated AI research unavailable:",
                researchError
            );

        }


        // ==================================================
        // STEP 3 — DISPLAY EVERYTHING IN ONE FLOW
        // ==================================================

        displayResults(
            data,
            integratedResearch
        );


    } catch (error) {

        console.error(
            "Patent analysis error:",
            error
        );


        showError(
            "Patent analysis failed.\n\n" +
            "Error: " +
            cleanResearchError(error.message)
        );

    } finally {

        if (loading) {

            loading.classList.remove("show");
            loading.classList.add("hidden");

        }


        setButtonLoading(false);

    }

}


// ======================================================
// LOADING MESSAGE
// ======================================================

function updateLoadingMessage(
    title,
    message
) {

    const loadingTitle =
        document.querySelector("#loading h3");

    const loadingText =
        document.querySelector("#loading p");


    if (loadingTitle) {
        loadingTitle.textContent = title;
    }


    if (loadingText) {
        loadingText.textContent = message;
    }

}


// ======================================================
// DISPLAY COMPLETE RESULTS
// ======================================================

function displayResults(
    data,
    researchData
) {

    const section =
        document.getElementById(
            "resultsSection"
        );


    const container =
        document.getElementById(
            "resultsContainer"
        );


    if (!container) {

        console.error(
            "resultsContainer was not found."
        );

        return;

    }


    if (section) {
        section.classList.add("show");
    }


    container.innerHTML = "";


    const resultQuery =
        document.getElementById(
            "resultQuery"
        );


    if (resultQuery) {

        resultQuery.textContent =
            "The submitted invention has been analyzed using NLP, TF-IDF vectorization, cosine similarity, multi-signal ranking and integrated AI research.";

    }


    const understanding =
        data.patent_understanding ||
        data.input_information ||
        {};


    // ==================================================
    // 01 — ANALYSIS PROCESS
    // ==================================================

    container.appendChild(
        createAnalysisProcessCard(
            Boolean(researchData)
        )
    );


    // ==================================================
    // 02 — PATENT OVERVIEW
    // ==================================================

    container.appendChild(
        createOverviewCard(
            understanding
        )
    );


    // ==================================================
    // 03 — INPUT INFORMATION
    // ==================================================

    container.appendChild(
        createInputInformationCard(
            data.input_information || {}
        )
    );


    // ==================================================
    // 04 — PATENT UNDERSTANDING
    // ==================================================

    container.appendChild(
        createUnderstandingCard(
            understanding
        )
    );


    // ==================================================
    // 05 — SIMILAR PATENTS
    // ==================================================

    const heading =
        document.createElement("div");

    heading.className =
        "results-heading";


    heading.innerHTML =
        "<h2>Similar Patents</h2>" +
        "<p>Existing patents ranked according to textual similarity and multi-signal relevance.</p>";


    container.appendChild(heading);


    if (
        !data.results ||
        data.results.length === 0
    ) {

        const empty =
            document.createElement("div");

        empty.className =
            "result-card";

        empty.innerHTML =
            "<h3>No Similar Patents Found</h3>" +
            "<p>Try entering a more detailed technical description containing the main components, technologies and application of the invention.</p>";

        container.appendChild(empty);

    } else {

        data.results.forEach(
            function(patent) {

                container.appendChild(
                    createPatentResultCard(
                        patent
                    )
                );

            }
        );

    }


    // ==================================================
    // 06+ — AUTOMATIC AI + LIVE RESEARCH
    // ==================================================

    if (researchData) {

        renderLiveResearchPanel(
            researchData,
            container
        );

    }


    // ==================================================
    // METHODOLOGY
    // ==================================================

    container.appendChild(
        createMethodologyCard(
            data
        )
    );


    // ==================================================
    // DISCLAIMER
    // ==================================================

    const disclaimer =
        document.createElement("div");

    disclaimer.className =
        "analysis-disclaimer";


    disclaimer.innerHTML =
        "<strong>Important:</strong> " +
        escapeHTML(
            data.disclaimer ||
            "Similarity results are intended for analytical and research purposes only. They should not be treated as legal advice or as a definitive patentability opinion."
        );


    container.appendChild(disclaimer);


    // ==================================================
    // PDF REPORT
    // ==================================================

    const reportArea =
        document.getElementById(
            "reportAction"
        );


    if (reportArea) {
        reportArea.classList.remove("hidden");
    }


    const resultsNavLink =
        document.getElementById(
            "resultsNavLink"
        );


    if (resultsNavLink) {

        resultsNavLink.classList.remove("hidden");
        resultsNavLink.classList.add("active-nav-link");

    }


    if (section) {

        section.scrollIntoView({
            behavior: "smooth"
        });

    }

}


// ======================================================
// ANALYSIS PROCESS CARD
// ======================================================

function createAnalysisProcessCard(
    hasIntegratedResearch
) {

    const card =
        document.createElement("div");

    card.className =
        "result-card analysis-process-card";


    const steps = [

        [
            "01",
            "Input Validation",
            "Validate and normalize the submitted invention description or extracted document text."
        ],

        [
            "02",
            "Invention Understanding",
            "Identify the generated title, technical field, domain, keywords and core concepts."
        ],

        [
            "03",
            "Technical Feature Extraction",
            "Map technologies, application domains and technical concepts from the invention."
        ],

        [
            "04",
            "Prior-Art Search",
            "Compare the invention against the trained patent database using TF-IDF and cosine similarity."
        ],

        [
            "05",
            "Multi-Signal Ranking",
            "Rank the closest patents using text similarity, technology match, domain match and concept overlap."
        ],

        [
            "06",
            hasIntegratedResearch
                ? "Live AI Research"
                : "AI Research",

            hasIntegratedResearch
                ? "Automatically search live prior art and research literature, then generate AI suggestions and novelty guidance."
                : "The live research stage was unavailable. Local patent analysis is still available."
        ],

        [
            "07",
            "Patent Recommendation",
            "Provide filing guidance, suggested patent type and an editable specification draft when requested."
        ],

        [
            "08",
            "Report Generation",
            "Generate the PDF report containing the completed patent analysis."
        ]

    ];


    let html =
        "<div class='result-section-title'>Analysis Process</div>" +
        "<p class='process-intro'>The result below follows the same order used by the PatentAI analysis pipeline.</p>" +
        "<div class='analysis-process-list'>";


    steps.forEach(function(step) {

        html +=
            "<div class='analysis-process-item'>" +

                "<span class='process-number'>" +
                    escapeHTML(step[0]) +
                "</span>" +

                "<div>" +

                    "<h4>" +
                        escapeHTML(step[1]) +
                    "</h4>" +

                    "<p>" +
                        escapeHTML(step[2]) +
                    "</p>" +

                "</div>" +

            "</div>";

    });


    html +=
        "</div>";


    card.innerHTML =
        html;


    return card;

}


// ======================================================
// OVERVIEW CARD
// ======================================================

function createOverviewCard(
    understanding
) {

    const card =
        document.createElement("div");


    card.className =
        "result-card patent-overview";


    const title =
        escapeHTML(
            understanding.generated_title ||
            understanding.title ||
            "Patent Analysis Result"
        );


    const field =
        escapeHTML(
            understanding.technical_field ||
            understanding.field ||
            "Technology / Engineering"
        );


    const summary =
        escapeHTML(
            understanding.summary ||
            "The submitted invention has been analyzed against the patent database."
        );


    card.innerHTML =
        "<div class='result-section-title'>Patent Overview</div>" +

        "<h2 class='patent-main-title'>" +
            title +
        "</h2>" +

        "<div class='overview-field'>" +
            "<strong>Technical Field:</strong> " +
            field +
        "</div>" +

        "<div class='overview-summary'>" +
            "<strong>Analysis Summary</strong>" +
            "<p>" +
                summary +
            "</p>" +
        "</div>";


    return card;

}


// ======================================================
// INPUT INFORMATION CARD
// ======================================================

function createInputInformationCard(
    inputInfo
) {

    const card =
        document.createElement("div");


    card.className =
        "result-card";


    const title =
        escapeHTML(
            inputInfo.generated_title ||
            inputInfo.title ||
            "Patent Analysis Result"
        );


    const field =
        escapeHTML(
            inputInfo.technical_field ||
            inputInfo.field ||
            "Technology / Engineering"
        );


    const domain =
        escapeHTML(
            inputInfo.primary_domain ||
            inputInfo.domain ||
            "Not specified"
        );


    card.innerHTML =
        "<div class='result-section-title'>Patent Information</div>" +

        "<div class='information-grid'>" +

            createInfoItem(
                "Patent Title",
                title
            ) +

            createInfoItem(
                "Technical Field",
                field
            ) +

            createInfoItem(
                "Primary Domain",
                domain
            ) +

        "</div>";


    return card;

}


// ======================================================
// UNDERSTANDING CARD
// ======================================================

function createUnderstandingCard(
    understanding
) {

    const card =
        document.createElement("div");


    card.className =
        "result-card";


    const keywords =
        understanding.keywords || [];


    const technologies =
        understanding.technologies || [];


    const domains =
        understanding.domains || [];


    const concepts =
        understanding.technical_concepts || [];


    card.innerHTML =
        "<div class='result-section-title'>Patent Understanding</div>" +

        "<div class='understanding-block'>" +
            "<h4>Keywords</h4>" +
            createTagsHTML(keywords) +
        "</div>" +

        "<div class='understanding-block'>" +
            "<h4>Technologies</h4>" +
            createTagsHTML(technologies) +
        "</div>" +

        "<div class='understanding-block'>" +
            "<h4>Application Domains</h4>" +
            createTagsHTML(domains) +
        "</div>" +

        "<div class='understanding-block'>" +
            "<h4>Technical Concepts</h4>" +
            createTagsHTML(concepts) +
        "</div>";


    return card;

}


// ======================================================
// PATENT RESULT CARD
// ======================================================

function createPatentResultCard(
    patent
) {

    const card =
        document.createElement("div");


    card.className =
        "result-card similar-patent-card";


    const title =
        escapeHTML(
            patent.title ||
            patent.generated_title ||
            "Patent Analysis Result"
        );


    const field =
        escapeHTML(
            patent.field ||
            patent.technical_field ||
            "Technology / Engineering"
        );


    const ipc =
        escapeHTML(
            patent.ipc ||
            patent.ipc_classification ||
            "Classification unavailable"
        );


    const context =
        escapeHTML(
            patent.context ||
            patent.summary ||
            patent.description ||
            "Patent context unavailable."
        );


    const similarity =
        Number(
            patent.similarity || 0
        ).toFixed(2);


    const similarityNumber =
        Math.max(
            0,
            Math.min(
                100,
                Number(similarity)
            )
        );


    const similarityLabel =
        escapeHTML(
            patent.similarity_label ||
            "Text Similarity"
        );


    const relevance =
        Number(
            patent.relevance_score || 0
        ).toFixed(2);


    const relevanceLabel =
        escapeHTML(
            patent.relevance_label ||
            "Relevance"
        );


    const technologies =
        patent.technologies || [];


    const domains =
        patent.domains || [];


    const concepts =
        patent.overlapping_concepts || [];


    const rank =
        patent.rank || 1;


    card.innerHTML =
        "<div class='similar-patent-header'>" +

            "<div class='rank-badge'>" +
                "#" +
                escapeHTML(rank) +
            "</div>" +

            "<div class='similar-patent-title'>" +
                title +
            "</div>" +

            "<div class='similarity-score'>" +

                "<strong>" +
                    similarity +
                    "%" +
                "</strong>" +

                "<span>" +
                    similarityLabel +
                "</span>" +

            "</div>" +

        "</div>" +

        "<div class='patent-meta-grid'>" +

            createInfoItem(
                "Technical Field",
                field
            ) +

            createInfoItem(
                "IPC Classification",
                ipc
            ) +

            createInfoItem(
                "Relevance",
                relevance +
                "% (" +
                relevanceLabel +
                ")"
            ) +

        "</div>" +

        "<div class='similarity-bar-container'>" +

            "<div class='similarity-bar'>" +

                "<div class='similarity-fill' " +
                    "style='width:" +
                    similarityNumber +
                    "%'>" +
                "</div>" +

            "</div>" +

        "</div>" +

        "<div class='patent-context'>" +

            "<h4>Patent Context</h4>" +

            "<p>" +
                context +
            "</p>" +

        "</div>" +

        "<div class='patent-tags'>" +

            "<div>" +
                "<strong>Technologies:</strong>" +
                createInlineTagsHTML(technologies) +
            "</div>" +

            "<div>" +
                "<strong>Domains:</strong>" +
                createInlineTagsHTML(domains) +
            "</div>" +

            "<div>" +
                "<strong>Overlapping Concepts:</strong>" +
                createInlineTagsHTML(concepts) +
            "</div>" +

        "</div>";


    return card;

}


// ======================================================
// INFORMATION ITEM
// ======================================================

function createInfoItem(
    label,
    value
) {

    return (
        "<div class='info-item'>" +

            "<span class='info-label'>" +
                escapeHTML(label) +
            "</span>" +

            "<span class='info-value'>" +
                escapeHTML(value) +
            "</span>" +

        "</div>"
    );

}


// ======================================================
// TAG HTML
// ======================================================

function createTagsHTML(
    items
) {

    if (
        !items ||
        items.length === 0
    ) {

        return (
            "<span class='tag muted-tag'>" +
                "Not detected" +
            "</span>"
        );

    }


    return items
        .map(function(item) {

            return (
                "<span class='tag'>" +
                    escapeHTML(item) +
                "</span>"
            );

        })
        .join(" ");

}


// ======================================================
// INLINE TAGS
// ======================================================

function createInlineTagsHTML(
    items
) {

    if (
        !items ||
        items.length === 0
    ) {

        return (
            "<span class='muted-text'>" +
                "Not detected" +
            "</span>"
        );

    }


    return (
        "<span class='inline-tags'>" +

            items
                .map(function(item) {

                    return (
                        "<span class='mini-tag'>" +
                            escapeHTML(item) +
                        "</span>"
                    );

                })
                .join("") +

        "</span>"
    );

}


// ======================================================
// METHODOLOGY CARD
// ======================================================

function createMethodologyCard(
    data
) {

    const card =
        document.createElement("div");


    card.className =
        "result-card methodology-card";


    const method =
        data.analysis_method || {};


    const weights =
        method.ranking_weights || {};


    card.innerHTML =
        "<div class='result-section-title'>Analysis Method</div>" +

        "<div class='method-grid'>" +

            createInfoItem(
                "Model",
                method.model ||
                "TF-IDF + Cosine Similarity"
            ) +

            createInfoItem(
                "Vectorization",
                method.vectorization ||
                "TF-IDF"
            ) +

            createInfoItem(
                "Similarity",
                method.similarity ||
                "Cosine Similarity"
            ) +

            createInfoItem(
                "Ranking",
                method.ranking ||
                "Multi-Signal Ranking"
            ) +

            createInfoItem(
                "Results",
                String(
                    data.total_results ||
                    (
                        data.results
                            ? data.results.length
                            : 0
                    )
                )
            ) +

            createInfoItem(
                "Database",
                method.database ||
                "Patent Dataset"
            ) +

        "</div>" +

        "<div class='ranking-weights'>" +

            "<h4>Ranking Weights</h4>" +

            "<p>" +

                "Text Similarity: " +
                escapeHTML(
                    weights.text_similarity ||
                    "45%"
                ) +

                " | Technology Match: " +
                escapeHTML(
                    weights.technology_match ||
                    "20%"
                ) +

                " | Domain Match: " +
                escapeHTML(
                    weights.domain_match ||
                    "20%"
                ) +

                " | Concept Overlap: " +
                escapeHTML(
                    weights.concept_overlap ||
                    "15%"
                ) +

            "</p>" +

        "</div>";


    return card;

}


// ======================================================
// RESEARCH REVIEW CARD
// ======================================================

function createResearchReviewCard(
    review
) {

    const card =
        document.createElement("div");


    card.className =
        "result-card research-review-card";


    const assessment =
        escapeHTML(
            review.overall_assessment ||
            "No assessment available."
        );


    const existingWork =
        escapeHTML(
            review.existing_work ||
            "No existing work summary available."
        );


    const recommendation =
        escapeHTML(
            review.research_recommendation ||
            "No research recommendation available."
        );


    const highestRelevance =
        formatPercentage(
            review.highest_relevance
        );


    const highestSimilarity =
        formatPercentage(
            review.highest_similarity
        );


    const highestPatent =
        escapeHTML(
            review.highest_relevance_patent ||
            "Not available"
        );


    card.innerHTML =
        "<div class='result-section-title'>Research Review</div>" +

        "<div class='research-review-content'>" +

            "<div class='review-item'>" +
                "<h4>Overall Assessment</h4>" +
                "<p>" +
                    assessment +
                "</p>" +
            "</div>" +

            "<div class='review-item'>" +
                "<h4>Existing Work</h4>" +
                "<p>" +
                    existingWork +
                "</p>" +
            "</div>" +

            "<div class='review-item'>" +
                "<h4>Highest Relevance</h4>" +
                "<p>" +
                    highestRelevance +
                    " — " +
                    highestPatent +
                "</p>" +
            "</div>" +

            "<div class='review-item'>" +
                "<h4>Highest Similarity</h4>" +
                "<p>" +
                    highestSimilarity +
                "</p>" +
            "</div>" +

            "<div class='review-item'>" +
                "<h4>Research Recommendation</h4>" +
                "<p>" +
                    recommendation +
                "</p>" +
            "</div>" +

        "</div>";


    return card;

}


// ======================================================
// RENDER LIVE RESEARCH PANEL
// ======================================================

function renderLiveResearchPanel(
    data,
    targetContainer
) {

    let html = "";


    // ==================================================
    // STEP 06 — LIVE PRIOR ART
    // ==================================================

    html +=
        "<div class='research-step-title'>" +
            "<span>06</span>" +
            "<div>" +
                "<h3>Live Prior-Art Research</h3>" +
                "<p>Fresh patent records related to the analyzed invention.</p>" +
            "</div>" +
        "</div>";


    if (data.live_prior_art_error) {

        html +=
            '<p class="live-error-note">' +
                "Live patent search is temporarily unavailable: " +
                escapeHTML(
                    cleanResearchError(
                        data.live_prior_art_error
                    )
                ) +
            "</p>";

    } else if (
        !data.live_prior_art ||
        data.live_prior_art.length === 0
    ) {

        html +=
            "<p>No closely matching live patents were found.</p>";

    } else {

        data.live_prior_art.forEach(
            function(patent) {

                const title =
                    escapeHTML(
                        patent.title ||
                        "Untitled patent"
                    );


                const publication =
                    escapeHTML(
                        patent.publication_number ||
                        ""
                    );


                const filingDate =
                    escapeHTML(
                        patent.filing_date ||
                        ""
                    );


                const assignee =
                    escapeHTML(
                        patent.assignee ||
                        ""
                    );


                html +=
                    '<div class="live-research-item">';


                if (patent.url) {

                    html +=
                        '<a href="' +
                        escapeAttr(patent.url) +
                        '" target="_blank" rel="noopener noreferrer">' +
                        title +
                        "</a>";

                } else {

                    html +=
                        "<strong>" +
                        title +
                        "</strong>";

                }


                html +=
                    "<br>" +
                    "<small>" +
                    publication +
                    (
                        filingDate
                            ? " • Filed: " + filingDate
                            : ""
                    ) +
                    (
                        assignee
                            ? " • " + assignee
                            : ""
                    ) +
                    "</small>" +
                    "</div>";

            }
        );

    }


    // ==================================================
    // STEP 07 — AI SUGGESTIONS
    // ==================================================

    html +=
        "<div class='research-step-title'>" +
            "<span>07</span>" +
            "<div>" +
                "<h3>AI Suggestions & Novelty Assessment</h3>" +
                "<p>" +
                    "AI-generated guidance based on the invention and research findings." +
                    (
                        data.llm_powered
                            ? " LLM-enhanced."
                            : ""
                    ) +
                "</p>" +
            "</div>" +
        "</div>";


    if (data.novelty_assessment) {

        html +=
            '<div class="live-research-item">' +
                "<strong>Novelty assessment:</strong> " +
                escapeHTML(
                    data.novelty_assessment
                ) +
            "</div>";

    }


    if (
        data.suggestions &&
        data.suggestions.length > 0
    ) {

        data.suggestions.forEach(
            function(suggestion) {

                html +=
                    '<div class="suggestion-item">' +
                        escapeHTML(suggestion) +
                    "</div>";

            }
        );

    } else {

        html +=
            "<p>No suggestions were generated.</p>";

    }


    if (!data.llm_powered) {

        html +=
            '<p class="live-error-note">' +
                "Using built-in suggestions. Configure the Groq API key on the backend for richer, idea-specific AI suggestions and step-by-step guidance." +
            "</p>";

    }


    // ==================================================
    // SUGGESTED PATENT TYPE
    // ==================================================

    if (
        data.specification_draft &&
        data.specification_draft.patent_type
    ) {

        const patentType =
            data.specification_draft.patent_type;


        html +=
            '<div class="live-research-item">' +

                "<h3>🏷️ Suggested Patent Type: " +
                    escapeHTML(
                        patentType.type
                    ) +
                "</h3>" +

                "<small>" +
                    escapeHTML(
                        patentType.reason
                    ) +
                "</small>" +

            "</div>";

    }


    // ==================================================
    // FILING JURISDICTION / COUNTRY FILTER
    // ==================================================

    if (data.jurisdiction_info) {

        const jurisdiction =
            data.jurisdiction_info;

        html +=
            '<div class="live-research-item">' +

                "<h3>🌍 Filing Jurisdiction: " +
                    escapeHTML(jurisdiction.country_name) +
                "</h3>" +

                "<p><strong>Patent office:</strong> " +
                    escapeHTML(jurisdiction.patent_office) +
                "</p>" +

                "<p><strong>Governing law:</strong> " +
                    escapeHTML(jurisdiction.governing_law) +
                "</p>";

        if (
            jurisdiction.filing_route &&
            jurisdiction.filing_route.length > 0
        ) {

            html +=
                "<p><strong>Filing route:</strong></p><ol>";

            jurisdiction.filing_route.forEach(
                function(step) {

                    html +=
                        "<li>" +
                            escapeHTML(step) +
                        "</li>";

                }
            );

            html += "</ol>";

        }

        html +=
                "<p><strong>Typical pendency:</strong> " +
                    escapeHTML(jurisdiction.typical_pendency) +
                "</p>" +

                "<p><strong>Typical official fees:</strong> " +
                    escapeHTML(jurisdiction.typical_official_fees) +
                "</p>" +

                "<p><strong>Novelty standard:</strong> " +
                    escapeHTML(jurisdiction.local_novelty_note) +
                "</p>" +

                "<small>Selected/detected filing country: " +
                    escapeHTML(data.country || jurisdiction.code) +
                    ". You can change this with the 'Filing Country' " +
                    "dropdown above and re-run the research." +
                "</small>" +

            "</div>";

    }


    // ==================================================
    // STEP 08 — RELATED RESEARCH PAPERS
    // ==================================================

    html +=
        "<div class='research-step-title'>" +
            "<span>08</span>" +
            "<div>" +
                "<h3>Related Research Papers</h3>" +
                "<p>Research literature connected to the technical idea.</p>" +
            "</div>" +
        "</div>";


    if (
        data.related_research_papers_error
    ) {

        html +=
            '<p class="live-error-note">' +
                "Research paper search is temporarily unavailable: " +
                escapeHTML(
                    cleanResearchError(
                        data.related_research_papers_error
                    )
                ) +
            "</p>";

    } else if (
        !data.related_research_papers ||
        data.related_research_papers.length === 0
    ) {

        html +=
            "<p>No closely related papers were found.</p>";

    } else {

        data.related_research_papers.forEach(
            function(paper) {

                const authors =
                    (
                        paper.authors &&
                        paper.authors.length > 0
                    )
                        ? paper.authors.join(", ")
                        : "Unknown authors";


                html +=
                    '<div class="live-research-item">';


                if (paper.url) {

                    html +=
                        '<a href="' +
                        escapeAttr(paper.url) +
                        '" target="_blank" rel="noopener noreferrer">' +
                        escapeHTML(
                            paper.title
                        ) +
                        "</a>";

                } else {

                    html +=
                        "<strong>" +
                        escapeHTML(
                            paper.title
                        ) +
                        "</strong>";

                }


                html +=
                    " (" +
                    escapeHTML(
                        paper.year || "n.d."
                    ) +
                    ")" +
                    "<br>" +
                    "<small>" +
                    escapeHTML(authors) +
                    "</small>" +
                    "</div>";

            }
        );

    }


    // ==================================================
    // STEP 09 — DEVELOPMENT GUIDANCE
    // ==================================================

    html +=
        "<div class='research-step-title'>" +
            "<span>09</span>" +
            "<div>" +
                "<h3>Step-by-Step Development Guidance</h3>" +
                "<p>Recommended implementation/documentation sequence for this invention.</p>" +
            "</div>" +
        "</div>";


    if (
        data.build_steps &&
        data.build_steps.length > 0
    ) {

        data.build_steps.forEach(
            function(step, index) {

                html +=
                    '<div class="live-research-item">' +

                        "<strong>" +
                            (index + 1) +
                            ". " +
                            escapeHTML(
                                step.title
                            ) +
                        "</strong>" +

                        "<br>" +

                        escapeHTML(
                            step.description
                        ) +

                    "</div>";

            }
        );

    } else {

        html +=
            "<p>No build steps were generated.</p>";

    }


    // ==================================================
    // STEP 10 — PATENT FILING DECISION
    // ==================================================

    html +=
        "<div class='research-step-title'>" +
            "<span>10</span>" +
            "<div>" +
                "<h3>Patent Filing Decision</h3>" +
                "<p>Choose whether to continue to the editable specification draft.</p>" +
            "</div>" +
        "</div>" +

        '<div class="live-research-item">' +

            "<h3>Do you want to proceed toward filing this idea as a patent?</h3>" +

            "<p>Based on the research above, choose how you'd like to continue:</p>" +

            '<button type="button" class="analyze-button research-button" ' +
                'style="width:auto;display:inline-block;margin-right:10px;" ' +
                'onclick="handleFilingDecision(true)">' +
                "✅ Yes, draft the specification" +
            "</button>" +

            '<button type="button" class="analyze-button" ' +
                'style="width:auto;display:inline-block;background:#64748b;" ' +
                'onclick="handleFilingDecision(false)">' +
                "❌ No, keep this as research only" +
            "</button>" +

            '<div id="filingDecisionNote"></div>' +

        "</div>";


    // ==================================================
    // SPECIFICATION SECTION
    // ==================================================

    html +=
        '<div id="specSection" class="hidden">' +

            "<h3>📝 Draft Patent Specification (edit before generating PDF)</h3>";


    if (data.specification_draft) {

        const spec =
            data.specification_draft;


        const claims =
            Array.isArray(spec.claims)
                ? spec.claims.join("\n")
                : "";


        html +=

            '<div class="live-research-item">' +
                '<label for="specTitle"><strong>Title</strong></label><br>' +
                '<input type="text" id="specTitle" class="spec-input" value="' +
                    escapeAttr(spec.title || "") +
                '">' +
            "</div>" +

            '<div class="live-research-item">' +
                '<label for="specField"><strong>Field of the Invention</strong></label><br>' +
                '<textarea id="specField" class="spec-textarea" rows="2">' +
                    escapeHTML(spec.field_of_invention || "") +
                "</textarea>" +
            "</div>" +

            '<div class="live-research-item">' +
                '<label for="specBackground"><strong>Background</strong></label><br>' +
                '<textarea id="specBackground" class="spec-textarea" rows="3">' +
                    escapeHTML(spec.background || "") +
                "</textarea>" +
            "</div>" +

            '<div class="live-research-item">' +
                '<label for="specSummary"><strong>Summary</strong></label><br>' +
                '<textarea id="specSummary" class="spec-textarea" rows="3">' +
                    escapeHTML(spec.summary || "") +
                "</textarea>" +
            "</div>" +

            '<div class="live-research-item">' +
                '<label for="specDescription"><strong>Detailed Description</strong></label><br>' +
                '<textarea id="specDescription" class="spec-textarea" rows="5">' +
                    escapeHTML(spec.detailed_description || "") +
                "</textarea>" +
            "</div>" +

            '<div class="live-research-item">' +
                '<label for="specClaims"><strong>Claims</strong> (one per line)</label><br>' +
                '<textarea id="specClaims" class="spec-textarea" rows="4">' +
                    escapeHTML(claims) +
                "</textarea>" +
            "</div>" +

            '<div class="live-research-item">' +
                '<label for="specAbstract"><strong>Abstract</strong></label><br>' +
                '<textarea id="specAbstract" class="spec-textarea" rows="3">' +
                    escapeHTML(spec.abstract || "") +
                "</textarea>" +
            "</div>" +

            '<p class="live-error-note">' +
                escapeHTML(
                    spec.drafting_note || ""
                ) +
            "</p>";

    }


    html +=
        "</div>";


    // ==================================================
    // ADD TO RESULT FLOW
    // ==================================================

    if (targetContainer) {

        const card =
            document.createElement("div");


        card.className =
            "result-card live-research-card integrated-research-card";


        card.innerHTML =
            "<div class='result-section-title'>" +
                "AI Research & Recommendations" +
            "</div>" +

            "<div class='research-flow-badge'>" +
                "Live research + AI suggestions are automatically included in this analysis." +
            "</div>" +

            html;


        targetContainer.appendChild(card);

        return;

    }

}


// ======================================================
// ESCAPE ATTRIBUTE
// ======================================================

function escapeAttr(
    text
) {

    if (text === null || text === undefined) {
        return "";
    }


    return String(text)
        .replace(/&/g, "&amp;")
        .replace(/"/g, "&quot;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");

}


// ======================================================
// READ SPECIFICATION
// ======================================================

function collectSpecificationOverride() {

    const titleEl =
        document.getElementById("specTitle");

    if (!titleEl) {
        return null;
    }


    const fieldEl =
        document.getElementById("specField");

    const backgroundEl =
        document.getElementById("specBackground");

    const summaryEl =
        document.getElementById("specSummary");

    const descriptionEl =
        document.getElementById("specDescription");

    const claimsEl =
        document.getElementById("specClaims");

    const abstractEl =
        document.getElementById("specAbstract");


    const claims =
        claimsEl
            ? claimsEl.value
                .split("\n")
                .map(function(line) {
                    return line.trim();
                })
                .filter(function(line) {
                    return line.length > 0;
                })
            : [];


    return {

        title:
            titleEl.value.trim(),

        field_of_invention:
            fieldEl
                ? fieldEl.value.trim()
                : "",

        background:
            backgroundEl
                ? backgroundEl.value.trim()
                : "",

        summary:
            summaryEl
                ? summaryEl.value.trim()
                : "",

        detailed_description:
            descriptionEl
                ? descriptionEl.value.trim()
                : "",

        claims:
            claims,

        abstract:
            abstractEl
                ? abstractEl.value.trim()
                : ""

    };

}


// ======================================================
// FILING DECISION
// ======================================================

function handleFilingDecision(
    wantsToFile
) {

    proceedToFileDecision =
        wantsToFile;


    const specSection =
        document.getElementById(
            "specSection"
        );


    const note =
        document.getElementById(
            "filingDecisionNote"
        );


    if (wantsToFile) {

        if (specSection) {
            specSection.classList.remove("hidden");
        }


        if (note) {

            note.innerHTML =
                "<p>Great — the draft specification below is now included, and will be part of your downloaded PDF. Remember to have a patent agent review the claims before any real filing.</p>";

        }

    } else {

        if (specSection) {
            specSection.classList.add("hidden");
        }


        if (note) {

            note.innerHTML =
                "<p>No problem — this will stay as research only. The downloaded PDF will include your prior-art and suggestion findings, but not the draft specification or claims.</p>";

        }

    }


    const researchReportButton =
        document.getElementById(
            "researchReportButton"
        );


    if (researchReportButton) {
        researchReportButton.classList.remove("hidden");
    }

}


// ======================================================
// GENERATE PDF REPORT
// ======================================================

async function generatePDFReport() {

    hideError();


    const text =
        document
            .getElementById("patentText")
            .value
            .trim();


    const topN =
        parseInt(
            document
                .getElementById("topN")
                .value
        );


    const filingCountry = getFilingCountry();


    if (!text) {

        showError(
            "Please analyze a patent before generating the PDF report."
        );

        return;

    }


    const button =
        document.querySelector(
            ".generate-report-button"
        );


    if (button) {

        button.disabled = true;

        button.textContent =
            "⏳ Generating PDF...";

    }


    try {

        const response =
            await fetch(
                API_URL + "/generate-report",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        text: text,
                        top_n: topN,
                        country: filingCountry
                    })
                }
            );


        if (!response.ok) {

            let message =
                "Unable to generate PDF report.";


            try {

                const errorData =
                    await response.json();


                if (errorData.detail) {

                    message =
                        typeof errorData.detail === "string"
                            ? errorData.detail
                            : JSON.stringify(
                                errorData.detail
                            );

                }

            } catch (e) {
                console.log(
                    "Could not read PDF error."
                );
            }


            throw new Error(message);

        }


        const data =
            await response.json();


        if (data.success === false) {

            throw new Error(
                data.message ||
                "PDF generation failed."
            );

        }


        const reportName =
            data.report ||
            "patent_analysis_report.pdf";


        const reportURL =
            API_URL +
            "/reports/" +
            encodeURIComponent(
                reportName
            ) +
            "?t=" +
            Date.now();


        window.open(
            reportURL,
            "_blank"
        );


        alert(
            "Patent analysis PDF report generated successfully."
        );


    } catch (error) {

        console.error(
            "PDF generation error:",
            error
        );


        showError(
            "PDF generation failed.\n\n" +
            "Error: " +
            cleanResearchError(error.message)
        );


    } finally {

        if (button) {

            button.disabled = false;

            button.textContent =
                "📄 Generate PDF Report";

        }

    }

}


// ======================================================
// GENERATE FULL RESEARCH PDF
// ======================================================

async function generateResearchPDFReport() {

    hideError();


    const text =
        document
            .getElementById("patentText")
            .value
            .trim();


    const topN =
        parseInt(
            document
                .getElementById("topN")
                .value
        );


    const filingCountry = getFilingCountry();


    if (!text) {

        showError(
            "Please research an idea before generating the PDF report."
        );

        return;

    }


    const button =
        document.getElementById(
            "researchReportButton"
        );


    if (button) {

        button.disabled = true;

        button.textContent =
            "⏳ Generating PDF...";

    }


    try {

        const response =
            await fetch(
                API_URL + "/research-report",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({

                        text:
                            text,

                        top_n:
                            topN,

                        country:
                            filingCountry,

                        proceed_to_file:
                            proceedToFileDecision,

                        specification_override:
                            proceedToFileDecision === true
                                ? collectSpecificationOverride()
                                : null

                    })
                }
            );


        if (!response.ok) {

            let message =
                "Unable to generate research PDF report.";


            try {

                const errorData =
                    await response.json();


                if (errorData.detail) {

                    message =
                        typeof errorData.detail === "string"
                            ? errorData.detail
                            : JSON.stringify(
                                errorData.detail
                            );

                }

            } catch (e) {

                console.log(
                    "Could not read research PDF error."
                );

            }


            throw new Error(message);

        }


        const data =
            await response.json();


        if (data.success === false) {

            throw new Error(
                data.message ||
                "Research PDF generation failed."
            );

        }


        const reportName =
            data.report ||
            "ai_research_report.pdf";


        const reportURL =
            API_URL +
            "/reports/" +
            encodeURIComponent(
                reportName
            ) +
            "?t=" +
            Date.now();


        window.open(
            reportURL,
            "_blank"
        );


        alert(
            "AI research PDF report generated successfully."
        );


    } catch (error) {

        console.error(
            "Research PDF generation error:",
            error
        );


        showError(
            "Research PDF generation failed.\n\n" +
            "Error: " +
            cleanResearchError(error.message)
        );


    } finally {

        if (button) {

            button.disabled = false;

            button.textContent =
                "📄🌐 Download Full Research PDF";

        }

    }

}


// ======================================================
// BUTTON LOADING
// ======================================================

function setButtonLoading(
    loading
) {

    if (!analyzeButton) {
        return;
    }


    const buttonText =
        document.getElementById(
            "buttonText"
        );


    const buttonIcon =
        document.getElementById(
            "buttonIcon"
        );


    analyzeButton.disabled =
        loading;


    if (loading) {

        if (buttonText) {
            buttonText.textContent =
                "Analyzing Patent...";
        }


        if (buttonIcon) {
            buttonIcon.textContent =
                "⏳";
        }

    } else {

        if (buttonText) {
            buttonText.textContent =
                "Analyze Patent";
        }


        if (buttonIcon) {
            buttonIcon.textContent =
                "🔍";
        }

    }

}


// ======================================================
// ERROR HANDLING
// ======================================================

function showError(
    message
) {

    const safeMessage =
        cleanResearchError(message);


    if (!errorMessage) {

        alert(
            safeMessage
        );

        return;

    }


    errorMessage.textContent =
        safeMessage;


    errorMessage.classList.remove(
        "hidden"
    );


    errorMessage.classList.add(
        "show"
    );

}


function hideError() {

    if (!errorMessage) {
        return;
    }


    errorMessage.textContent =
        "";


    errorMessage.classList.add(
        "hidden"
    );


    errorMessage.classList.remove(
        "show"
    );

}


// ======================================================
// HTML SECURITY
// ======================================================

function escapeHTML(
    value
) {

    const div =
        document.createElement("div");


    div.textContent =
        String(
            value === null ||
            value === undefined
                ? ""
                : value
        );


    return div.innerHTML;

}


// Compatibility alias
function escapeHtml(value) {
    return escapeHTML(value);
}


// ======================================================
// FORMAT PERCENTAGE
// ======================================================

function formatPercentage(
    value
) {

    const number =
        Number(value || 0);


    if (
        number <= 1 &&
        number > 0
    ) {

        return (
            number * 100
        ).toFixed(2) + "%";

    }


    return (
        number.toFixed(2)
    ) + "%";

}


// ======================================================
// AI RESEARCH FUNCTION
// ======================================================
// Kept for compatibility.
// The normal user flow does NOT need this button.
// Analyze Patent automatically calls /research.

let lastResearchWasUsed = false;
let lastResearchText = "";
let lastResearchTopN = 5;
let proceedToFileDecision = null;


async function researchIdea() {

    const text =
        document
            .getElementById("patentText")
            .value
            .trim();


    const topN =
        parseInt(
            document
                .getElementById("topN")
                .value
        );


    const filingCountry = getFilingCountry();


    if (!text) {

        showError(
            "Please enter a patent/invention idea first."
        );

        return;

    }


    try {

        const response =
            await fetch(
                API_URL + "/research",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({
                        text: text,
                        top_n: topN,
                        country: filingCountry
                    })
                }
            );


        if (!response.ok) {

            throw new Error(
                "AI research service is temporarily unavailable."
            );

        }


        const data =
            await response.json();


        if (data.success === false) {

            throw new Error(
                data.message ||
                "AI research failed."
            );

        }


        displayResults(
            {
                success: true,
                query: data.query,
                input_information:
                    data.idea_understanding,
                patent_understanding:
                    data.idea_understanding,
                results:
                    data.local_prior_art || [],
                total_results:
                    (
                        data.local_prior_art || []
                    ).length,
                disclaimer:
                    data.disclaimer
            },
            data
        );


    } catch (error) {

        showError(
            "AI research failed.\n\n" +
            cleanResearchError(
                error.message
            )
        );

    }

}


// ======================================================
// INITIALIZE
// ======================================================

document.addEventListener(
    "DOMContentLoaded",
    function() {

        updateCharacterCount();


        // IMPORTANT:
        // Remove the separate Live AI Research button.
        removeSeparateResearchButton();


        // Prevent long URLs/text from overflowing cards.
        applyResultOverflowProtection();


        const reportAction =
            document.getElementById(
                "reportAction"
            );


        if (reportAction) {
            reportAction.classList.add("hidden");
        }


        const resultsNavLink =
            document.getElementById(
                "resultsNavLink"
            );


        if (resultsNavLink) {
            resultsNavLink.classList.add("hidden");
        }


        const resultsSection =
            document.getElementById(
                "resultsSection"
            );


        if (resultsSection) {
            resultsSection.classList.remove("show");
        }


        console.log(
            "PatentAI frontend initialized."
        );


        console.log(
            "Automatic AI research: ENABLED"
        );


        console.log(
            "Separate Research Idea Online button: REMOVED"
        );


        console.log(
            "Backend:",
            API_URL
        );

    }
);