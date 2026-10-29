# 🛡️ AegisAI — Integrated Cybersecurity Monitoring & Threat Detection Framework

**An AI-assisted cybersecurity framework for network monitoring, threat detection, vulnerability assessment, and security incident management.**

AegisAI is a cybersecurity project that brings together machine learning, security monitoring, backend services, and a dashboard to help visualize and investigate potential threats. It combines Python-based analysis with a Java Spring Boot backend and supporting data-streaming and database components.

> **Project status:** Academic major project / development prototype.

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Problem Statement](#-problem-statement)
- [Objectives](#-objectives)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Installation and Setup](#-installation-and-setup)
- [Running the Application](#-running-the-application)
- [Demonstration Guide](#-demonstration-guide)
- [Security and Responsible Use](#-security-and-responsible-use)
- [Limitations](#-limitations)
- [Future Enhancements](#-future-enhancements)
- [Contributors](#-contributors)
- [License](#-license)

---

## 🔍 Overview

Modern organizations generate large amounts of network and system activity, making it difficult to identify suspicious behavior, investigate potential threats, and maintain visibility across security events.

AegisAI explores an integrated approach to cybersecurity monitoring by combining machine learning, security analysis, backend services, and dashboard visualizations.

The framework includes components for network traffic monitoring, threat detection, vulnerability assessment, malware scanning, authentication, incident management, and security reporting.

The project also explores streaming security events through Apache Kafka and storing application data in a database for analysis and visualization.

## 🎯 Problem Statement

Traditional security monitoring workflows can involve multiple disconnected tools for network analysis, vulnerability assessment, malware inspection, and incident tracking. This can make it harder to obtain a unified view of security-related activity.

AegisAI aims to provide an integrated prototype that brings selected cybersecurity monitoring and analysis capabilities into a common framework.

## 🎯 Objectives

- Monitor and analyze network traffic.
- Explore machine-learning-based network threat detection.
- Present security-related information through a dashboard.
- Support vulnerability assessment and malware scanning.
- Organize security incidents and threat alerts.
- Integrate backend services, databases, and event-streaming components.
- Provide a foundation for future improvements in cybersecurity automation and analysis.

---

## 🚀 Key Features

### 1. Network Monitoring

- Collect and inspect network traffic using the project's network-monitoring components.
- Represent relevant network events for analysis.
- Support traffic analysis and suspicious-activity investigation.

### 2. Machine Learning-Based Threat Detection

- Use machine-learning models to analyze network-related features.
- Explore classification of network activity into threat-related categories.
- Maintain trained model artifacts for supported experiments and detection workflows.

The repository includes machine-learning experiments involving datasets such as UNSW-NB15.

### 3. Security Dashboard

The dashboard provides a visual interface for presenting selected security information, such as:

- Network traffic and monitoring events.
- Threat alerts and detection results.
- Vulnerability information.
- Security incident data.
- Summary visualizations and reports.

The panels and displayed data depend on the modules and services configured for the demonstration.

### 4. Vulnerability Assessment

- Support vulnerability-related analysis.
- Organize findings by severity and other available attributes.
- Provide a foundation for tracking and reviewing identified vulnerabilities.

### 5. Malware Analysis

- Include YARA-based scanning capabilities.
- Support malware-related analysis workflows.
- Include VirusTotal integration for supported file or indicator checks when an API key is configured.

External scanning services may require an API key and network connectivity.

### 6. Incident Management

- Support the creation and management of security incidents through the backend.
- Organize incident information and status.
- Provide a foundation for investigating and tracking potential security events.

### 7. Event Streaming and Backend Integration

- Use Apache Kafka for supported event-streaming workflows.
- Use Java and Spring Boot for backend services and APIs.
- Integrate database-backed application functionality.

### 8. Security Reporting

- Present selected security findings and monitoring information.
- Support reporting and visualization of available data.
- Provide a starting point for further investigation and documentation.

---

## 🏗️ System Architecture

AegisAI is organized around cooperating monitoring, analysis, backend, and visualization components.

```text
                 ┌──────────────────────────┐
                 │ Network / Security Data  │
                 └────────────┬─────────────┘
                              │
                 ┌────────────▼─────────────┐
                 │ Network Monitoring       │
                 │ and Data Processing      │
                 └────────────┬─────────────┘
                              │
                 ┌────────────▼─────────────┐
                 │ Machine Learning and     │
                 │ Security Analysis        │
                 └────────────┬─────────────┘
                              │
                 ┌────────────▼─────────────┐
                 │ Kafka Event Streaming    │
                 │ (Supported Workflows)    │
                 └────────────┬─────────────┘
                              │
                 ┌────────────▼─────────────┐
                 │ Backend Services         │
                 │ Java / Spring Boot       │
                 └────────────┬─────────────┘
                              │
                 ┌────────────▼─────────────┐
                 │ Database and Application │
                 │ Data                     │
                 └────────────┬─────────────┘
                              │
                 ┌────────────▼─────────────┐
                 │ Security Dashboard       │
                 │ and Reporting            │
                 └──────────────────────────┘
```

**Architecture note:** This diagram is a conceptual view of the project. Individual components may run separately, and the complete end-to-end data flow depends on their configuration and integration.

---

## 🧰 Technology Stack

| Category | Technologies |
|---|---|
| Programming languages | Python, Java |
| Backend framework | Flask, Spring Boot |
| Event streaming | Apache Kafka |
| Databases | MySQL and PostgreSQL configurations/components |
| Machine learning | scikit-learn and associated model artifacts |
| Network analysis | Pcap4J and Python network-analysis components |
| Malware analysis | YARA, optional VirusTotal integration |
| Frontend | HTML, CSS, JavaScript |
| Build tools | Maven |
| Development environment | Visual Studio Code, Python virtual environments |

The technologies used by individual modules may differ. Refer to their configuration and dependency files before running a particular component.

---

## 📁 Project Structure

The following is a simplified overview of the repository.

```text
AegisAI/
│
├── app.py
├── capture_packets.py
├── generate_dataset.py
├── kafka_consumer_ml.py
├── kafka_producer.py
├── load_data_to_db.py
├── train_model.py
├── improve_model.py
├── virustotal_check.py
├── vulnerability_check.py
├── yara_scan.py
│
├── ml/
│   └── Machine-learning experiments
│
├── models/
│   └── Trained models and evaluation artifacts
│
├── data/
│   └── Dataset files used by supported experiments
│
├── research/
│   ├── audit/
│   └── paper/
│
├── rules/
│   └── malware_rules.yar
│
├── static/
│   └── Dashboard assets
│
├── templates/
│   └── Flask dashboard templates
│
├── src/
│   ├── main/
│   │   ├── java/
│   │   └── resources/
│   └── test/
│
├── pom.xml
├── mvnw
├── mvnw.cmd
├── requirements.txt
├── .env.example
└── README.md
```

This structure is a high-level guide. Individual modules may have additional dependencies and configuration requirements.

---

## ⚙️ Prerequisites

Before setting up AegisAI, install the tools required for the components you intend to run:

- Git, if cloning the repository.
- Python and pip.
- Java Development Kit compatible with the project's Maven configuration.
- Maven Wrapper, included in the repository.
- A supported database server and database account.
- Apache Kafka for the workflows that use event streaming.
- An IDE or editor such as Visual Studio Code.

Some components may require additional operating-system permissions, network access, or third-party API credentials.

---

## 📥 Installation and Setup

### Option A: Download the project

1. Download the ZIP archive from the repository.
2. Extract it into a local folder.
3. Open the extracted folder in Visual Studio Code.
4. Open a terminal in the project directory.

### Option B: Clone the repository

```bash
git clone https://github.com/Kajal2005-arch/AegisAI.git
cd AegisAI
```

### 1. Create a Python virtual environment

On Windows PowerShell:

```powershell
python -m venv aegis_env
.\aegis_env\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

### 2. Install Python dependencies

If `requirements.txt` is present:

```powershell
python -m pip install -r requirements.txt
```

If installation fails, check the Python version and the package requirements for the specific module.

### 3. Configure environment variables

Create a local `.env` file using `.env.example` as the template.

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure the variables required by the component you want to run.

Depending on the module, these may include:

- Database connection settings.
- A database password.
- A JWT signing secret for the Spring Boot application.
- A VirusTotal API key for the integration that uses it.
- Other service-specific configuration.

**Security requirements:**

- Never commit `.env` to Git.
- Never share private API keys or database credentials.
- Do not use placeholder secrets in a real deployment.
- Use your own local credentials and keep them outside source control.

### 4. Configure the database

Install and start the database required by the selected module.

Before starting the application:

1. Create or configure the required database.
2. Set the relevant connection variables in `.env` or the supported environment.
3. Verify that the database service is running.
4. Check the module's configuration for any required schema or initialization steps.

AegisAI contains multiple database-related components. Use the configuration for the module you intend to demonstrate rather than assuming every module shares one database setup.

### 5. Configure Apache Kafka

For workflows that depend on Kafka:

1. Install or configure Kafka.
2. Start the Kafka service using its supported configuration.
3. Confirm the configured broker address and port.
4. Verify the relevant producer and consumer settings.

Kafka is not required to run components that do not use it.

### 6. Prepare the Java backend

From the repository root, use the Maven Wrapper on Windows:

```powershell
.\mvnw.cmd --version
```

Run the project's available tests:

```powershell
.\mvnw.cmd test
```

Resolve any configuration or dependency errors before launching the backend.

---

## ▶️ Running the Application

AegisAI contains multiple application components, so the exact startup sequence depends on the workflow being demonstrated.

### Python dashboard

From the project root, with the Python environment activated and required configuration installed:

```powershell
python app.py
```

If the Flask application starts successfully, open the local URL printed in the terminal. The default Flask development address is often `http://127.0.0.1:5000`, but use the address displayed by the running application.

### Java Spring Boot backend

In a separate terminal:

```powershell
.\mvnw.cmd spring-boot:run
```

The backend may require the database and other configured services to be available first.

### Other components

The Kafka producer, Kafka consumer, packet-capture, machine-learning, and scanning scripts may need to be started separately according to their dependencies.

Do not run every script simultaneously without checking its purpose and configuration.

**Troubleshooting:** If the dashboard loads but shows empty data, verify that the required backend, database, event-streaming services, and data-producing components are running and correctly configured.

---

## 🖥️ Demonstration Guide

For a project demonstration, follow the workflow supported by your current setup:

1. Start the required services.
2. Launch the relevant application or dashboard.
3. Show the available monitoring and analysis panels.
4. Demonstrate the supported machine-learning or security-analysis workflow.
5. Explain how results are presented and interpreted.
6. Show the available incident, vulnerability, or reporting functionality.
7. Explain limitations and distinguish actual detection results from sample or synthetic data.

A successful dashboard launch does not by itself prove that every backend service or detection component is functioning end to end.

---

## 🔐 Security and Responsible Use

AegisAI is intended for educational, research, and authorized defensive-security use.

- Only capture or analyze network traffic that you are authorized to inspect.
- Use malware-scanning features only with appropriate authorization and safe test material.
- Never upload confidential or sensitive files to external scanning services without permission.
- Store credentials in local environment variables or other appropriate secret-management systems.
- Do not commit passwords, API keys, tokens, private keys, or production configuration.
- Treat machine-learning detections as indicators for investigation, not as definitive proof of malicious activity.
- Test the system in an isolated or controlled environment when possible.

---

## ⚠️ Limitations

- Detection quality depends on the data, feature engineering, trained models, and evaluation methodology.
- Model results from one dataset may not generalize to other network environments.
- Not every module necessarily operates as a single integrated pipeline.
- External services may require API credentials and connectivity.
- Local setup depends on compatible software versions and service configuration.
- The project is an academic development prototype and should not be treated as a production-ready security platform without further engineering, validation, and security review.

---

## 🔮 Future Enhancements

Potential areas for future work include:

- Improving model generalization and evaluation on unseen environments.
- Expanding automated correlation of network events and threat alerts.
- Improving observability and error reporting across services.
- Strengthening authentication, authorization, and secret management.
- Adding reproducible deployment instructions and automated tests.
- Improving integration between monitoring, detection, incident management, and reporting components.
- Evaluating detection quality under controlled and realistic conditions.

---

## 👥 Contributors

AegisAI is developed as a collaborative academic cybersecurity project.

Add the names, GitHub profiles, and specific contributions of the project team here.

- **Project lead:** Add name and contribution.
- **Contributor:** Add name and contribution.
- **Contributor:** Add name and contribution.

Contributions, feedback, and suggestions are welcome in accordance with the project's collaboration guidelines.

---

## 📄 License

Before making this repository public, add a license that reflects the team's intended permissions for reuse and redistribution. If the project includes third-party datasets, code, models, or rules, check their individual licenses and attribution requirements first.

---

**AegisAI — Exploring intelligent cybersecurity monitoring through machine learning, security analysis, and integrated application services.**
