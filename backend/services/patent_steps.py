# ============================================================
# PATENT DEVELOPMENT STEP GENERATOR
# ============================================================

def detect_technologies(text):

    text = text.lower()

    technologies = []

    technology_keywords = {

        "Artificial Intelligence": [
            "artificial intelligence",
            "ai",
            "intelligent system",
            "ai based",
            "ai-based"
        ],

        "Machine Learning": [
            "machine learning",
            "ml model",
            "classification",
            "prediction",
            "predictive"
        ],

        "Deep Learning": [
            "deep learning",
            "neural network",
            "cnn",
            "convolutional neural network",
            "lstm",
            "transformer"
        ],

        "Computer Vision": [
            "image processing",
            "image recognition",
            "image classification",
            "image detection",
            "object detection",
            "visual features",
            "plant leaves",
            "images of",
            "camera",
            "video processing",
            "computer vision"
        ],

        "Natural Language Processing": [
            "natural language processing",
            "nlp",
            "text analysis",
            "text classification",
            "sentiment analysis",
            "language model"
        ],

        "Internet of Things": [
            "internet of things",
            "iot",
            "sensor",
            "sensors",
            "smart device",
            "connected device"
        ],

        "Blockchain": [
            "blockchain",
            "distributed ledger",
            "smart contract",
            "cryptocurrency"
        ],

        "Robotics": [
            "robot",
            "robotic",
            "robotics",
            "autonomous robot"
        ],

        "Cloud Computing": [
            "cloud computing",
            "cloud platform",
            "cloud server",
            "cloud storage"
        ]

    }

    for technology, keywords in technology_keywords.items():

        for keyword in keywords:

            if keyword in text:

                technologies.append(
                    technology
                )

                break

    if not technologies:

        technologies.append(
            "Technology not specifically detected"
        )

    return technologies


# ============================================================
# DOMAIN DETECTION
# ============================================================

def detect_domain(text):

    text = text.lower()

    domain_keywords = {

        "Agriculture": [
            "agriculture",
            "agricultural",
            "crop",
            "crops",
            "plant",
            "plants",
            "farming",
            "farmer",
            "soil",
            "irrigation",
            "leaf",
            "leaves",
            "fertilizer",
            "pesticide",
            "harvest"
        ],

        "Healthcare": [
            "healthcare",
            "health",
            "medical",
            "patient",
            "hospital",
            "medicine",
            "diagnosis",
            "treatment",
            "clinical",
            "disease"
        ],

        "Communication / Networking": [
            "communication",
            "network",
            "networking",
            "wireless",
            "transmission",
            "terminal",
            "signal",
            "protocol",
            "internet"
        ],

        "Energy": [
            "energy",
            "electricity",
            "power",
            "solar",
            "battery",
            "electrical",
            "grid",
            "distribution"
        ],

        "Transportation": [
            "vehicle",
            "automobile",
            "transportation",
            "traffic",
            "road",
            "railway",
            "aircraft",
            "navigation"
        ],

        "Robotics / Automation": [
            "robot",
            "robotics",
            "automation",
            "automated",
            "autonomous"
        ],

        "Artificial Intelligence / Computer Science": [
            "artificial intelligence",
            "machine learning",
            "deep learning",
            "software",
            "algorithm",
            "computer",
            "computing",
            "neural network",
            "data processing"
        ]

    }

    scores = {}

    for domain, keywords in domain_keywords.items():

        score = 0

        for keyword in keywords:

            if keyword in text:
                score += 1

        scores[domain] = score

    best_domain = max(
        scores,
        key=scores.get
    )

    if scores[best_domain] == 0:

        return "General Engineering"

    return best_domain


# ============================================================
# DEVELOPMENT STEPS
# ============================================================

def generate_development_steps(
    text,
    domain,
    technologies
):

    text = text.lower()

    # --------------------------------------------------------
    # AGRICULTURE + COMPUTER VISION
    # --------------------------------------------------------

    if (
        domain == "Agriculture"
        and "Computer Vision" in technologies
    ):

        return [

            "Define the crop diseases and plant conditions to be detected",

            "Collect and label images of healthy and diseased plant leaves",

            "Preprocess the images by resizing, cleaning and normalizing them",

            "Extract relevant visual features from the plant images",

            "Select a suitable machine learning or deep learning classification model",

            "Train the model using the labeled crop disease dataset",

            "Evaluate the model using accuracy, precision, recall and F1-score",

            "Deploy the trained model for automatic crop disease detection"

        ]

    # --------------------------------------------------------
    # AGRICULTURE + MACHINE LEARNING
    # --------------------------------------------------------

    if (
        domain == "Agriculture"
        and "Machine Learning" in technologies
    ):

        return [

            "Define the agricultural problem and expected prediction",

            "Collect agricultural data from suitable sources",

            "Clean and preprocess the collected dataset",

            "Select important features related to the agricultural problem",

            "Select and configure a suitable machine learning algorithm",

            "Train the machine learning model using the prepared dataset",

            "Evaluate the model using suitable performance metrics",

            "Deploy the trained model for agricultural decision support"

        ]

    # --------------------------------------------------------
    # HEALTHCARE + AI
    # --------------------------------------------------------

    if (
        domain == "Healthcare"
        and (
            "Artificial Intelligence" in technologies
            or "Machine Learning" in technologies
        )
    ):

        return [

            "Define the medical problem and required prediction or diagnosis",

            "Collect an appropriate and properly labeled medical dataset",

            "Clean and preprocess the medical data",

            "Extract relevant medical features from the dataset",

            "Select a suitable machine learning or AI model",

            "Train the model using the prepared medical dataset",

            "Evaluate the model using accuracy, precision, recall and F1-score",

            "Deploy the system for assisting medical analysis or prediction"

        ]

    # --------------------------------------------------------
    # COMPUTER VISION
    # --------------------------------------------------------

    if "Computer Vision" in technologies:

        return [

            "Define the image-based problem and expected output",

            "Collect and label a suitable image dataset",

            "Preprocess and normalize the collected images",

            "Extract relevant visual features from the images",

            "Select a suitable computer vision or deep learning model",

            "Train the model using the prepared image dataset",

            "Evaluate the model using appropriate performance metrics",

            "Deploy the trained computer vision system"

        ]

    # --------------------------------------------------------
    # NLP
    # --------------------------------------------------------

    if "Natural Language Processing" in technologies:

        return [

            "Define the language processing problem and expected output",

            "Collect and prepare a suitable text dataset",

            "Clean and preprocess the text data",

            "Tokenize the text and extract relevant linguistic features",

            "Convert the text into numerical representations using NLP techniques",

            "Train a suitable NLP or machine learning model",

            "Evaluate the model using appropriate performance metrics",

            "Deploy the NLP system for real-world text processing"

        ]

    # --------------------------------------------------------
    # IOT
    # --------------------------------------------------------

    if "Internet of Things" in technologies:

        return [

            "Define the monitoring or automation requirements",

            "Identify and configure the required sensors and IoT devices",

            "Collect data from the connected devices",

            "Clean and preprocess the collected sensor data",

            "Develop the communication and data processing layer",

            "Implement the required analysis or prediction model",

            "Test the IoT system under different conditions",

            "Deploy and monitor the complete IoT solution"

        ]

    # --------------------------------------------------------
    # ROBOTICS
    # --------------------------------------------------------

    if "Robotics" in technologies:

        return [

            "Define the robotic task and operating environment",

            "Select the required sensors, actuators and hardware",

            "Design the robot control architecture",

            "Develop the perception and decision-making modules",

            "Implement the required control and navigation algorithms",

            "Test the robot under simulated and real conditions",

            "Evaluate performance and improve the control system",

            "Deploy the robotic system in the target environment"

        ]

    # --------------------------------------------------------
    # DEFAULT AI / ML
    # --------------------------------------------------------

    if (
        "Artificial Intelligence" in technologies
        or "Machine Learning" in technologies
        or "Deep Learning" in technologies
    ):

        return [

            "Define the problem and expected system output",

            "Collect and prepare a suitable dataset",

            "Clean and preprocess the collected data",

            "Select relevant features and representation techniques",

            "Select and configure a suitable AI or machine learning model",

            "Train the model using the prepared dataset",

            "Evaluate the model and improve its performance",

            "Deploy the trained AI system"

        ]

    # --------------------------------------------------------
    # GENERAL
    # --------------------------------------------------------

    return [

        "Define the problem and system requirements",

        "Collect and prepare the required data or resources",

        "Design the overall system architecture",

        "Develop and implement the core system components",

        "Configure the required algorithms or technologies",

        "Test the system using representative inputs",

        "Evaluate the results and improve the system",

        "Deploy the final system"

    ]


# ============================================================
# COMPLETE PROMPT ANALYSIS
# ============================================================

def analyze_prompt(prompt):

    domain = detect_domain(prompt)

    technologies = detect_technologies(prompt)

    steps = generate_development_steps(
        prompt,
        domain,
        technologies
    )

    return {

        "domain": domain,

        "technologies": technologies,

        "development_steps": steps

    }