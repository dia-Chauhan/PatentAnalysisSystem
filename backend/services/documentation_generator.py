# ============================================================
# DYNAMIC PATENT DOCUMENTATION GENERATOR
# ============================================================

import re


# ============================================================
# REQUEST UNDERSTANDING
# ============================================================

def understand_user_request(text):

    text = str(text or "").lower()

    request_types = []

    # --------------------------------------------------------
    # PATENT SEARCH
    # --------------------------------------------------------

    patent_words = [

        "patent",
        "similar patent",
        "existing patent",
        "prior art",
        "invention similarity",
        "patent search"

    ]

    if any(
        word in text
        for word in patent_words
    ):

        request_types.append(
            "patent_analysis"
        )


    # --------------------------------------------------------
    # DEVELOPMENT
    # --------------------------------------------------------

    development_words = [

        "develop",
        "development",
        "build",
        "implement",
        "implementation",
        "create",
        "make",
        "how to build",
        "how can i develop",
        "development steps",
        "workflow",
        "flow"

    ]

    if any(
        word in text
        for word in development_words
    ):

        request_types.append(
            "development"
        )


    # --------------------------------------------------------
    # DOCUMENTATION
    # --------------------------------------------------------

    documentation_words = [

        "documentation",
        "document",
        "complete documentation",
        "project report",
        "report",
        "technical documentation",
        "project document",
        "write documentation",
        "prepare documentation"

    ]

    if any(
        word in text
        for word in documentation_words
    ):

        request_types.append(
            "documentation"
        )


    # --------------------------------------------------------
    # REQUIREMENTS
    # --------------------------------------------------------

    requirement_words = [

        "requirement",
        "requirements",
        "functional requirements",
        "non functional",
        "hardware",
        "software requirements",
        "system requirements"

    ]

    if any(
        word in text
        for word in requirement_words
    ):

        request_types.append(
            "requirements"
        )


    # --------------------------------------------------------
    # TECHNOLOGY
    # --------------------------------------------------------

    technology_words = [

        "technology",
        "technologies",
        "tech stack",
        "tools",
        "framework",
        "software",
        "algorithm",
        "model"

    ]

    if any(
        word in text
        for word in technology_words
    ):

        request_types.append(
            "technology_analysis"
        )


    # --------------------------------------------------------
    # ARCHITECTURE
    # --------------------------------------------------------

    architecture_words = [

        "architecture",
        "system architecture",
        "design",
        "module",
        "modules",
        "components",
        "system design"

    ]

    if any(
        word in text
        for word in architecture_words
    ):

        request_types.append(
            "architecture"
        )


    # --------------------------------------------------------
    # TESTING
    # --------------------------------------------------------

    testing_words = [

        "test",
        "testing",
        "test cases",
        "testing strategy",
        "validation"

    ]

    if any(
        word in text
        for word in testing_words
    ):

        request_types.append(
            "testing"
        )


    # --------------------------------------------------------
    # IF USER ASKS GENERALLY
    # --------------------------------------------------------

    if not request_types:

        request_types.append(
            "general_analysis"
        )


    # --------------------------------------------------------
    # COMPLETE DOCUMENTATION
    # --------------------------------------------------------

    complete_documentation = any(

        phrase in text

        for phrase in [

            "complete documentation",
            "full documentation",
            "complete project",
            "full project",
            "project report",
            "complete report",
            "everything",
            "all documentation",
            "documentation and all"

        ]

    )


    # --------------------------------------------------------
    # DEVELOPMENT + DOCUMENTATION
    # --------------------------------------------------------

    development_requested = (
        "development"
        in request_types
    )


    documentation_requested = (
        "documentation"
        in request_types
    )


    return {

        "request_types":
            list(dict.fromkeys(
                request_types
            )),

        "complete_documentation":
            complete_documentation,

        "development_requested":
            development_requested,

        "documentation_requested":
            documentation_requested,

        "patent_analysis_requested":
            "patent_analysis"
            in request_types,

        "requirements_requested":
            "requirements"
            in request_types,

        "architecture_requested":
            "architecture"
            in request_types,

        "testing_requested":
            "testing"
            in request_types,

        "technology_requested":
            "technology_analysis"
            in request_types

    }


# ============================================================
# SAFE VALUE
# ============================================================

def safe_value(value, default="Not specified"):

    if value is None:
        return default

    if isinstance(value, list):

        if not value:
            return default

        return ", ".join(
            str(item)
            for item in value
        )

    value = str(value).strip()

    if not value:
        return default

    return value


# ============================================================
# PROJECT TITLE
# ============================================================

def generate_title(
    patent_text,
    understanding
):

    technologies = (
        understanding.get(
            "technologies",
            []
        )
    )

    domains = (
        understanding.get(
            "domains",
            []
        )
    )


    text = str(
        patent_text or ""
    ).strip()


    # --------------------------------------------------------
    # Agriculture
    # --------------------------------------------------------

    if (
        "Agriculture" in domains
        and "Computer Vision"
        in technologies
    ):

        return (
            "AI-Based Crop Disease "
            "Detection System"
        )


    # --------------------------------------------------------
    # Healthcare
    # --------------------------------------------------------

    if (
        "Healthcare" in domains
    ):

        return (
            "AI-Based Healthcare "
            "Analysis System"
        )


    # --------------------------------------------------------
    # Finance
    # --------------------------------------------------------

    if (
        "Finance" in domains
    ):

        return (
            "Intelligent Financial "
            "Analysis System"
        )


    # --------------------------------------------------------
    # IoT
    # --------------------------------------------------------

    if (
        "Internet of Things"
        in technologies
    ):

        return (
            "IoT-Based Intelligent "
            "Monitoring System"
        )


    # --------------------------------------------------------
    # Blockchain
    # --------------------------------------------------------

    if (
        "Blockchain"
        in technologies
    ):

        return (
            "Blockchain-Based "
            "Intelligent System"
        )


    # --------------------------------------------------------
    # Generic
    # --------------------------------------------------------

    if text:

        words = re.findall(
            r"[A-Za-z]+",
            text
        )

        meaningful = [

            word

            for word in words

            if len(word) > 4

        ][:8]


        if meaningful:

            return (
                "AI-Based "
                + " ".join(
                    meaningful[:5]
                )
                + " System"
            )


    return (
        "Intelligent Patent-Based "
        "Technology System"
    )


# ============================================================
# ABSTRACT
# ============================================================

def generate_abstract(
    title,
    domain,
    technologies
):

    technology_text = safe_value(
        technologies
    )

    return (

        f"The proposed system, titled "
        f"'{title}', is designed for the "
        f"{domain} domain. The system "
        f"integrates {technology_text} "
        f"to process relevant information, "
        f"identify meaningful patterns and "
        f"provide an intelligent solution "
        f"for the defined problem. The "
        f"proposed approach includes data "
        f"preparation, system development, "
        f"processing, analysis, evaluation "
        f"and deployment."

    )


# ============================================================
# OBJECTIVES
# ============================================================

def generate_objectives(
    domain,
    technologies
):

    objectives = [

        f"Develop an intelligent solution "
        f"for a problem in the "
        f"{domain} domain.",

        "Identify and process the data "
        "required by the proposed system.",

        "Apply suitable technologies and "
        "algorithms to solve the identified problem.",

        "Evaluate the performance and "
        "effectiveness of the proposed system.",

        "Provide a scalable and practical "
        "solution for real-world usage."

    ]


    for technology in technologies:

        if technology == "Artificial Intelligence":

            objectives.append(
                "Integrate artificial intelligence "
                "techniques for intelligent analysis."
            )

        elif technology == "Machine Learning":

            objectives.append(
                "Develop and evaluate a machine "
                "learning model for prediction or classification."
            )

        elif technology == "Computer Vision":

            objectives.append(
                "Process visual information and "
                "extract meaningful image features."
            )

        elif technology == "Natural Language Processing":

            objectives.append(
                "Process and analyze textual data "
                "using NLP techniques."
            )

        elif technology == "Internet of Things":

            objectives.append(
                "Collect and process data from "
                "connected IoT devices."
            )


    return objectives


# ============================================================
# REQUIREMENTS
# ============================================================

def generate_requirements(
    technologies
):

    software = [

        "Python",

        "FastAPI or equivalent backend framework",

        "Modern web browser",

        "Database system where required",

        "Required Python libraries",

        "Development environment such as VS Code"

    ]


    hardware = [

        "Computer or laptop",

        "Minimum 8 GB RAM recommended",

        "Internet connection",

        "Storage for dataset and trained models"

    ]


    if (
        "Computer Vision"
        in technologies
    ):

        software.extend([

            "OpenCV",

            "Image processing libraries",

            "Machine learning or deep learning framework"

        ])


    if (
        "Machine Learning"
        in technologies
        or "Deep Learning"
        in technologies
    ):

        software.extend([

            "NumPy",

            "Pandas",

            "Scikit-learn"

        ])


    if (
        "Natural Language Processing"
        in technologies
    ):

        software.extend([

            "NLTK or equivalent NLP library",

            "Scikit-learn"

        ])


    if (
        "Internet of Things"
        in technologies
    ):

        hardware.extend([

            "Required sensors",

            "IoT development board",

            "Communication module"

        ])


    return {

        "software":
            list(dict.fromkeys(
                software
            )),

        "hardware":
            list(dict.fromkeys(
                hardware
            ))

    }


# ============================================================
# SYSTEM ARCHITECTURE
# ============================================================

def generate_architecture(
    technologies
):

    architecture = [

        "User Interface",

        "Input / Data Collection Layer",

        "Data Preprocessing Layer",

        "Feature Extraction / Representation Layer",

        "Core Processing / AI Layer",

        "Result Analysis Layer",

        "Database / Storage Layer",

        "Output / Visualization Layer"

    ]


    if (
        "Computer Vision"
        in technologies
    ):

        architecture.insert(
            4,
            "Image Processing Layer"
        )


    if (
        "Natural Language Processing"
        in technologies
    ):

        architecture.insert(
            4,
            "NLP Processing Layer"
        )


    if (
        "Internet of Things"
        in technologies
    ):

        architecture.insert(
            1,
            "IoT Sensor Layer"
        )


    return architecture


# ============================================================
# MODULES
# ============================================================

def generate_modules(
    domain,
    technologies
):

    modules = [

        "User Management Module",

        "Input/Data Collection Module",

        "Data Preprocessing Module",

        "Core Analysis Module",

        "Result Generation Module",

        "Database/Storage Module",

        "Reporting Module"

    ]


    if (
        "Machine Learning"
        in technologies
        or "Deep Learning"
        in technologies
    ):

        modules.insert(
            4,
            "Machine Learning Model Module"
        )


    if (
        "Computer Vision"
        in technologies
    ):

        modules.insert(
            4,
            "Image Processing Module"
        )


    if (
        "Natural Language Processing"
        in technologies
    ):

        modules.insert(
            4,
            "Natural Language Processing Module"
        )


    return modules


# ============================================================
# TESTING
# ============================================================

def generate_testing():

    return [

        "Verify valid user input processing.",

        "Verify empty and invalid input handling.",

        "Test data preprocessing functionality.",

        "Test technology and domain detection.",

        "Test core analysis/model functionality.",

        "Test result generation.",

        "Test similarity ranking where applicable.",

        "Test system performance with different inputs.",

        "Test error handling and unexpected inputs.",

        "Perform end-to-end system testing."

    ]


# ============================================================
# FUTURE SCOPE
# ============================================================

def generate_future_scope(
    technologies
):

    scope = [

        "Integration with larger and continuously updated datasets.",

        "Improved semantic understanding using advanced NLP models.",

        "Integration of transformer-based language models.",

        "Cloud deployment and scalable processing.",

        "Advanced analytics and visualization.",

        "Automated report generation."

    ]


    if (
        "Machine Learning"
        in technologies
    ):

        scope.append(
            "Integration of more advanced machine learning models."
        )


    if (
        "Computer Vision"
        in technologies
    ):

        scope.append(
            "Real-time image and video analysis."
        )


    if (
        "Internet of Things"
        in technologies
    ):

        scope.append(
            "Real-time monitoring using connected devices."
        )


    return scope


# ============================================================
# DEVELOPMENT SUMMARY
# ============================================================

def generate_development_summary(
    development_steps
):

    return [

        {

            "step":
                index + 1,

            "description":
                step

        }

        for index, step
        in enumerate(
            development_steps
        )

    ]


# ============================================================
# COMPLETE DOCUMENTATION
# ============================================================

def generate_documentation(

    user_prompt,

    patent_text,

    analysis_text,

    request_understanding,

    patent_understanding,

    development_steps,

    similar_patents

):

    # --------------------------------------------------------
    # BASIC INFORMATION
    # --------------------------------------------------------

    technologies = (
        patent_understanding.get(
            "technologies",
            []
        )
    )


    domains = (
        patent_understanding.get(
            "domains",
            []
        )
    )


    domain = (

        domains[0]

        if domains

        else "General Technology"

    )


    title = generate_title(

        patent_text,

        patent_understanding

    )


    # --------------------------------------------------------
    # DETERMINE DOCUMENTATION LEVEL
    # --------------------------------------------------------

    complete = (
        request_understanding.get(
            "complete_documentation",
            False
        )
    )


    documentation_requested = (
        request_understanding.get(
            "documentation_requested",
            False
        )
    )


    # --------------------------------------------------------
    # BASE DOCUMENTATION
    # --------------------------------------------------------

    documentation = {

        "title":
            title,

        "domain":
            domain,

        "technologies":
            technologies,

        "user_request":
            user_prompt,

        "abstract":
            generate_abstract(

                title,

                domain,

                technologies

            ),

        "objectives":
            generate_objectives(

                domain,

                technologies

            ),

        "development_steps":
            generate_development_summary(

                development_steps

            )

    }


    # --------------------------------------------------------
    # ADD COMPLETE DOCUMENTATION
    # --------------------------------------------------------

    if complete or documentation_requested:

        documentation.update({

            "problem_statement": (

                "The proposed system addresses "
                "the need for an intelligent and "
                "systematic solution to the identified "
                "problem. The system aims to reduce "
                "manual processing, improve analysis "
                "and provide useful results through "
                "appropriate computational techniques."

            ),

            "existing_system": (

                "Existing approaches may depend on "
                "manual analysis, conventional "
                "processing methods or isolated "
                "software components. Such approaches "
                "may require significant effort and "
                "may not provide automated intelligent "
                "analysis."

            ),

            "proposed_system": (

                f"The proposed system applies "
                f"{safe_value(technologies)} "
                f"within the {domain} domain to "
                f"automate the required processing, "
                f"analysis and result generation."

            ),

            "functional_requirements":
                [

                    "The system shall accept user input.",

                    "The system shall preprocess the input.",

                    "The system shall identify relevant "
                    "domain and technologies.",

                    "The system shall execute the required "
                    "analysis.",

                    "The system shall generate meaningful results.",

                    "The system shall display the results "
                    "to the user."

                ],

            "non_functional_requirements":
                [

                    "The system should provide acceptable response time.",

                    "The system should be reliable.",

                    "The system should provide understandable results.",

                    "The system should handle invalid input safely.",

                    "The system should be maintainable and extensible."

                ],

            "software_requirements":
                generate_requirements(
                    technologies
                )["software"],

            "hardware_requirements":
                generate_requirements(
                    technologies
                )["hardware"],

            "system_architecture":
                generate_architecture(
                    technologies
                ),

            "modules":
                generate_modules(
                    domain,
                    technologies
                ),

            "testing":
                generate_testing(),

            "future_scope":
                generate_future_scope(
                    technologies
                ),

            "conclusion": (

                "The proposed system provides an "
                "intelligent approach to solving the "
                "identified problem by combining "
                "appropriate computational techniques "
                "with automated analysis. The system "
                "can be further improved through larger "
                "datasets, advanced models and real-world "
                "deployment."

            )

        })


    # --------------------------------------------------------
    # PATENT ANALYSIS REQUEST
    # --------------------------------------------------------

    if request_understanding.get(
        "patent_analysis_requested",
        False
    ):

        documentation[
            "similar_patents_summary"
        ] = [

            {

                "title":
                    patent.get(
                        "title",
                        "Untitled Patent"
                    ),

                "similarity":
                    patent.get(
                        "similarity",
                        0
                    )

            }

            for patent in similar_patents

        ]


    # --------------------------------------------------------
    # REQUIREMENTS REQUEST
    # --------------------------------------------------------

    if request_understanding.get(
        "requirements_requested",
        False
    ):

        documentation[
            "requirements"
        ] = generate_requirements(
            technologies
        )


    # --------------------------------------------------------
    # ARCHITECTURE REQUEST
    # --------------------------------------------------------

    if request_understanding.get(
        "architecture_requested",
        False
    ):

        documentation[
            "system_architecture"
        ] = generate_architecture(
            technologies
        )


    # --------------------------------------------------------
    # TESTING REQUEST
    # --------------------------------------------------------

    if request_understanding.get(
        "testing_requested",
        False
    ):

        documentation[
            "testing"
        ] = generate_testing()


    # --------------------------------------------------------
    # TECHNOLOGY REQUEST
    # --------------------------------------------------------

    if request_understanding.get(
        "technology_requested",
        False
    ):

        documentation[
            "technology_analysis"
        ] = {

            "domain":
                domain,

            "technologies":
                technologies,

            "description": (

                "The technologies were identified "
                "from the user's input using NLP-based "
                "keyword and contextual analysis."

            )

        }


    # --------------------------------------------------------
    # ALWAYS RETURN REQUEST TYPE
    # --------------------------------------------------------

    documentation[
        "requested_sections"
    ] = request_understanding.get(
        "request_types",
        []
    )


    documentation[
        "documentation_level"
    ] = (

        "complete"

        if complete

        else "dynamic"

    )


    return documentation