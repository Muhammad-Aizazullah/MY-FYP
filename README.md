<div align="center">

# 👁️‍🗨️ EyeSecure

### AI-Powered Multi-Camera Video Investigation & Security Event Detection Platform

*Turn hours of CCTV footage into a searchable visual memory — ask a question, get the clip.*

<br/>

![Status](https://img.shields.io/badge/status-Final%20Year%20Project-6366f1?style=for-the-badge)
![Python](https://img.shields.io/badge/python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React.js-frontend-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![YOLO](https://img.shields.io/badge/YOLO-detection-FF6F00?style=for-the-badge)
![Docker](https://img.shields.io/badge/Docker-deployment-2496ED?style=for-the-badge&logo=docker&logoColor=white)

<br/>

```
┌─────────────────────────────────────────────────────────────┐
│   "Show me a red bag left in Camera 3 after 8 PM."          │
│                                                             │
│   → 3 matches found · Camera 3 · 20:14:07 · 20:41:52        │
└─────────────────────────────────────────────────────────────┘
```

</div>

<br/>

## 📖 Table of Contents

<table>
<tr>
<td valign="top" width="50%">

- [🎯 Overview](#-overview)
- [❗ Problem Statement](#-problem-statement)
- [🎯 Objectives](#-objectives)
- [✨ Core Features](#-core-features)
- [🏗️ System Architecture](#️-system-architecture)
- [🔄 Data & Processing Pipeline](#-data--processing-pipeline)

</td>
<td valign="top" width="50%">

- [🔎 Natural-Language Search Flow](#-natural-language-search-flow)
- [🚨 Security Alert Engine](#-security-alert-engine)
- [🧰 Tech Stack](#-tech-stack)
- [💻 Hardware & Software Requirements](#-hardware--software-requirements)
- [🗓️ Project Timeline](#️-project-timeline)
- [👥 Team](#-team)
-  [📚 References](#-references)

</td>
</tr>
</table>

<br/>

---

## 🎯 Overview

> **EyeSecure** connects multiple authorized CCTV cameras to a single AI-powered dashboard — continuously watching, indexing, and understanding what happens on screen, so no one else has to.

<table>
<tr>
<td width="25%" align="center"><h3>📥</h3><b>Ingest</b><br/><sub>Live & recorded video from N cameras</sub></td>
<td width="25%" align="center"><h3>🧠</h3><b>Understand</b><br/><sub>Detect, track & index every event</sub></td>
<td width="25%" align="center"><h3>💬</h3><b>Ask</b><br/><sub>Natural-language semantic search</sub></td>
<td width="25%" align="center"><h3>🚨</h3><b>Act</b><br/><sub>Instant buzzer on rule violation</sub></td>
</tr>
</table>

<br/>

---

## ❗ Problem Statement

Existing CCTV deployments are good at **recording** and **viewing** video — but they provide no intelligent **investigation layer**.

| # | Pain Point | Why It Matters |
|:-:|---|---|
| 🔍 | **No semantic search** | Historical footage can't be searched with natural language |
| 📹 | **Camera ambiguity** | Investigating an incident is slow when the right camera isn't known in advance |
| 🏷️ | **No consistent indexing** | Objects/events aren't tagged with timestamps or camera IDs |
| 🔔 | **No live alerting** | Predefined security conditions need constant human attention |
| 🧩 | **Manual timeline building** | Reconstructing an incident across cameras is tedious and error-prone |
| 💾 | **Storage without retrieval** | Systems store huge volumes of video with no event-level access |

<br/>

---

## 🎯 Objectives

- [ ] Build a computer vision pipeline that detects & tracks objects across multiple camera feeds
- [ ] Continuously ingest live/recorded video through a centralized AI processing system
- [ ] Build a searchable visual memory — camera IDs, timestamps, object tracks, events, embeddings
- [ ] Implement natural-language video search returning timestamps + short evidence clips
- [ ] Support **camera-specific** search (camera named) *and* **global** search (no camera named)
- [ ] Implement configurable security rules (object + camera/area + time window) with instant buzzer alerts
- [ ] Detect & index events — entry/exit, object movement, abandoned objects, unusual activity
- [ ] Provide incident reconstruction — a chronological, cross-camera timeline
- [ ] Build a web dashboard for live monitoring, alerts, search, investigation & evidence review

<br/>

---

## ✨ Core Features

<table>
<tr>
<td width="50%" valign="top">

### 📡 Multi-Camera Monitoring
Connects to multiple authorized camera/video sources, streamed live to a centralized dashboard.

### 🎯 Object Detection & Tracking
YOLO-family detection + ByteTrack/DeepSORT tracking across consecutive frames.

### 🗂️ Event Detection & Indexing
Every event stored with timestamp, camera ID, object/event type, and evidence clip.

### 💬 Natural-Language Video Search
*"When did a red bag appear?"* → relevant timestamps, cameras, and clips.

### 🌐 Camera-Specific & Global Search
Scoped search when a camera is named; searches all cameras otherwise.

### ⏱️ Time-Based Filtering
Query by date/time window to narrow investigation scope instantly.

</td>
<td width="50%" valign="top">

### 🚨 Custom Rules & Real-Time Alerts
E.g. *"no red bag in Camera 3, 8–9 PM"* → instant audible buzzer on violation.

### 🧵 Incident Timeline & Reconstruction
Chronological, cross-camera event timeline for full incident context.

### 🎬 Evidence Playback & Management
Review/export only the relevant clips — not the full recording.

### 🖥️ Centralized Security Dashboard
Live feeds, alerts, search, timelines, and evidence — one interface.

### 🔐 Authentication & Role-Based Access
Admins vs. operators, each scoped to their permissions (JWT + bcrypt).

### 📝 Audit Logs & Alert Management
Full history of rule changes, alerts, and investigative actions.

</td>
</tr>
</table>

<br/>

---

## 🏗️ System Architecture

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#6366f1','primaryTextColor':'#fff','primaryBorderColor':'#4f46e5','lineColor':'#94a3b8','fontFamily':'Trebuchet MS'}}}%%
flowchart TB
    subgraph Sources["📹  CAMERA SOURCES"]
        direction LR
        C1["Camera 1<br/><sub>RTSP / IP</sub>"]
        C2["Camera 2"]
        C3["Camera N"]
    end

    subgraph Ingestion["⚙️  INGESTION & AI PROCESSING"]
        STREAM["Stream Manager<br/><sub>OpenCV</sub>"]
        QUEUE["Task Queue<br/><sub>Redis + Celery</sub>"]
        DET["Object Detection<br/><sub>YOLO</sub>"]
        TRACK["Object Tracking<br/><sub>ByteTrack / DeepSORT</sub>"]
        EVT["Event Detection Engine"]
        EMB["Embedding Generator<br/><sub>PyTorch / Transformers</sub>"]
    end

    subgraph Storage["🗄️  STORAGE LAYER"]
        PG[("PostgreSQL<br/><sub>users · cameras · events<br/>rules · alerts · logs</sub>")]
        VDB[("Vector DB<br/><sub>FAISS / ChromaDB</sub>")]
    end

    subgraph API["🔌  BACKEND API"]
        FAST["FastAPI REST Services"]
        AUTH["Auth Service<br/><sub>JWT + bcrypt</sub>"]
        ALERT["Alert Engine"]
    end

    subgraph Client["🖥️  FRONTEND"]
        DASH["React.js Dashboard"]
        NLQ["NL Search"]
        LIVE["Live Monitoring"]
        TIMELINE["Incident Timeline"]
    end

    BUZZ(["🔔 Audible Buzzer"])

    C1 & C2 & C3 --> STREAM --> QUEUE
    QUEUE --> DET --> TRACK --> EVT
    TRACK --> EMB
    EVT --> PG
    EMB --> VDB
    EVT --> ALERT --> BUZZ
    PG --> FAST
    VDB --> FAST
    AUTH --> FAST
    FAST --> DASH
    DASH --> NLQ & LIVE & TIMELINE

    classDef srcStyle fill:#1e293b,stroke:#475569,color:#fff,rx:8,ry:8
    classDef procStyle fill:#0f766e,stroke:#134e4a,color:#fff,rx:8,ry:8
    classDef storeStyle fill:#7c2d12,stroke:#431407,color:#fff,rx:8,ry:8
    classDef apiStyle fill:#1e40af,stroke:#1e3a8a,color:#fff,rx:8,ry:8
    classDef clientStyle fill:#581c87,stroke:#3b0764,color:#fff,rx:8,ry:8
    classDef buzzStyle fill:#b91c1c,stroke:#7f1d1d,color:#fff,rx:20,ry:20

    class C1,C2,C3 srcStyle
    class STREAM,QUEUE,DET,TRACK,EVT,EMB procStyle
    class PG,VDB storeStyle
    class FAST,AUTH,ALERT apiStyle
    class DASH,NLQ,LIVE,TIMELINE clientStyle
    class BUZZ buzzStyle

    style Sources fill:#0f172a,stroke:#334155,color:#e2e8f0
    style Ingestion fill:#042f2e,stroke:#134e4a,color:#e2e8f0
    style Storage fill:#27150a,stroke:#7c2d12,color:#e2e8f0
    style API fill:#0f1c3f,stroke:#1e40af,color:#e2e8f0
    style Client fill:#2e1065,stroke:#581c87,color:#e2e8f0
```

<br/>

---

## 🔄 Data & Processing Pipeline

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#0e7490','primaryTextColor':'#fff','primaryBorderColor':'#155e75','lineColor':'#94a3b8','fontFamily':'Trebuchet MS'}}}%%
flowchart LR
    A(["📥 Raw Video Frame"]) --> B["🧠 YOLO Detection"]
    B --> C["🔗 Object Tracking<br/><sub>ByteTrack / DeepSORT</sub>"]
    C --> D{"Event<br/>Trigger?"}
    D -- "zone entry · movement<br/>abandonment · etc." --> E["🏷️ Event Indexed"]
    D -- "no event" --> A
    E --> F["🧬 Generate Embedding"]
    F --> G[("Vector DB")]
    E --> H[("PostgreSQL")]
    E --> I{"Matches<br/>Active Rule?"}
    I -- yes --> J(["🚨 Buzzer + Alert"])
    I -- no --> K["Continue Monitoring"]

    classDef frame fill:#334155,stroke:#1e293b,color:#fff,rx:20,ry:20
    classDef ai fill:#0e7490,stroke:#155e75,color:#fff,rx:8,ry:8
    classDef evt fill:#166534,stroke:#14532d,color:#fff,rx:8,ry:8
    classDef store fill:#7c3aed,stroke:#5b21b6,color:#fff,rx:8,ry:8
    classDef alert fill:#b91c1c,stroke:#7f1d1d,color:#fff,rx:20,ry:20
    classDef decision fill:#334155,stroke:#0f172a,color:#fff

    class A frame
    class B,C ai
    class E evt
    class F,G,H store
    class J alert
    class D,I decision
```

<br/>

---

## 🔎 Natural-Language Search Flow

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#6366f1','primaryTextColor':'#fff','primaryBorderColor':'#4f46e5','actorBkg':'#1e293b','actorTextColor':'#fff','actorBorder':'#475569','signalColor':'#94a3b8','signalTextColor':'#e2e8f0','noteBkgColor':'#7c2d12','noteTextColor':'#fff','fontFamily':'Trebuchet MS'}}}%%
sequenceDiagram
    actor U as 🧑‍💼 Security Operator
    participant UI as 🖥️ React Dashboard
    participant API as 🔌 FastAPI Backend
    participant NLP as 🧠 Query Parser (LLM/RAG)
    participant VDB as 🗄️ Vector DB
    participant DB as 🗄️ PostgreSQL

    U->>UI: "Show me a red bag left in Camera 3 after 8 PM"
    UI->>API: POST /search {query}
    API->>NLP: Parse intent, entities, camera, time range
    NLP-->>API: {object: "red bag", camera: 3, time: ">20:00"}
    API->>VDB: Semantic similarity search
    VDB-->>API: Top matching event embeddings
    API->>DB: Fetch metadata
    DB-->>API: timestamps · clip paths · camera IDs
    API-->>UI: Ranked results
    UI-->>U: 🎬 Evidence clips & timeline
```

<br/>

---

## 🚨 Security Alert Engine

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#166534','primaryTextColor':'#fff','primaryBorderColor':'#14532d','lineColor':'#94a3b8','fontFamily':'Trebuchet MS'}}}%%
flowchart TD
    START(["🟢 Operator defines rule"]) --> RULE["Rule: Object + Camera/Area + Time Window"]
    RULE --> STORE[("Rule saved in PostgreSQL")]
    STORE --> MONITOR["👁️ Event Engine monitors live detections"]
    MONITOR --> CHECK{"Match: object + zone<br/>within time window?"}
    CHECK -- No --> MONITOR
    CHECK -- Yes --> FIRE(["🔔 Trigger Audible Buzzer"])
    FIRE --> LOG["Log alert + snapshot"]
    LOG --> NOTIFY["📲 Push alert to Dashboard"]
    NOTIFY --> ACK{"Operator<br/>acknowledges?"}
    ACK -- Yes --> RESOLVED(["✅ Alert Resolved"])
    ACK -- No --> NOTIFY

    classDef good fill:#166534,stroke:#14532d,color:#fff,rx:20,ry:20
    classDef bad fill:#b91c1c,stroke:#7f1d1d,color:#fff,rx:20,ry:20
    classDef neutral fill:#334155,stroke:#1e293b,color:#fff,rx:8,ry:8
    classDef decision fill:#0f172a,stroke:#334155,color:#fff

    class START,RESOLVED good
    class FIRE bad
    class RULE,STORE,MONITOR,LOG,NOTIFY neutral
    class CHECK,ACK decision
```

<br/>

---

## 🧰 Tech Stack

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#6366f1','primaryTextColor':'#fff','primaryBorderColor':'#4f46e5','lineColor':'#94a3b8','fontFamily':'Trebuchet MS'}}}%%
mindmap
  root((👁️ EyeSecure))
    🧠 AI / Vision
      YOLO
      ByteTrack / DeepSORT
      OpenCV
      PyTorch & Transformers
    🔎 Search & Retrieval
      FAISS
      ChromaDB
    ⚙️ Backend
      FastAPI
      PostgreSQL
      Redis
      Celery
    🔐 Security
      JWT
      bcrypt
    🖥️ Frontend
      React.js
    🐳 DevOps
      Docker
      Git & GitHub
```

<br/>

<div align="center">

| Layer | Technology | Purpose |
|:---:|:---:|---|
| 🧑‍💻 IDE | **VS Code** | Development, debugging, testing |
| 🐍 Language | **Python** | AI/ML, video processing, backend logic |
| ⚙️ Backend | **FastAPI** | REST APIs linking frontend, AI, DB, cameras |
| 🎥 Vision | **OpenCV** | Frame reading & video processing |
| 🎯 Detection | **YOLO** | Real-time object detection |
| 🔗 Tracking | **ByteTrack / DeepSORT** | Multi-object tracking across frames |
| 🧬 Embeddings | **PyTorch & Transformers** | Representations for semantic search |
| 🔎 Vector Search | **FAISS / ChromaDB** | Store & search video embeddings |
| 🗄️ Database | **PostgreSQL** | Users, cameras, events, rules, alerts, logs |
| ⏱️ Async Tasks | **Redis + Celery** | Background processing, inference, alerts |
| 🔐 Auth | **JWT + bcrypt** | Sessions & password security |
| 🖥️ Frontend | **React.js** | Dashboard, search UI, timelines, playback |
| 🌿 Version Control | **Git & GitHub** | Source control & collaboration |
| 🐳 Deployment | **Docker** | Containerized deployment (local/GPU/cloud) |

</div>

<br/>

---

## 💻 Hardware & Software Requirements

<table>
<tr>
<td valign="top" width="50%">

### 🖥️ Hardware

| Component | Minimum | Recommended |
|---|---|---|
| Processor | i5 / Ryzen 5 | Higher-tier CPU |
| RAM | 8 GB | 16 GB |
| Storage | 512 GB SSD | More (video + models) |
| GPU | — | NVIDIA CUDA-compatible |
| Cameras | Webcam / files | IP / RTSP cameras |
| Alert Device | PC speaker | Dedicated buzzer |
| Network | Stable LAN/Wi-Fi | Stable LAN/Wi-Fi |

</td>
<td valign="top" width="50%">

### 🧩 Software

| Component | Requirement |
|---|---|
| OS | Windows 10/11 or Ubuntu 22.04+ |
| Editor | Visual Studio Code |
| Version Control | Git & GitHub |
| Deployment | Docker (local GPU / cloud) |
| Browser | Chrome / Firefox |

</td>
</tr>
</table>

<br/>

---

## 🗓️ Project Timeline

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#6366f1','primaryTextColor':'#fff','primaryBorderColor':'#4f46e5','lineColor':'#94a3b8','fontFamily':'Trebuchet MS', 'taskTextColor':'#fff','sectionBkgColor':'#1e293b','altSectionBkgColor':'#0f172a','gridColor':'#334155','todayLineColor':'#f43f5e'}}}%%
gantt
    title 📅 EyeSecure — Year-Long FYP Timeline
    dateFormat  YYYY-MM-DD
    axisFormat  %b

    section 🧱 Foundation
    Requirements & Research       :a1, 2026-09-01, 4w
    CV Pipeline Setup (YOLO/CV)   :a2, after a1, 5w

    section 🧠 Core AI
    Object Tracking Integration   :b1, after a2, 4w
    Event Detection & Indexing    :b2, after b1, 5w
    Embeddings & Vector Search    :b3, after b2, 4w

    section ⚙️ Platform
    Backend APIs (FastAPI)        :c1, after b1, 6w
    Multi-Camera Integration      :c2, after c1, 4w
    Alert Engine & Rules          :c3, after c2, 3w

    section 🖥️ Frontend & Delivery
    Dashboard (React)             :d1, after c1, 6w
    Natural-Language Search UI    :d2, after b3, 4w
    Incident Timeline & Evidence  :d3, after d2, 3w

    section ✅ Finalization
    Testing & Evaluation          :e1, after d3, 4w
    Deployment (Docker)           :e2, after e1, 2w
    Documentation & Defense Prep  :e3, after e2, 2w
```

<br/>

---

## 👥 Team

<div align="center">

| 👤 Name | 🆔 Roll No. |
|:---:|:---:|
| **Ahmad Abdullah** | 23F0763 |
| **Um e Habiba** | 23F0740 |
| **M. Aizazullah** | 23F0664 |

**Supervisor:** Dr. Hafiz Tayyab Javaid
📍 Department of Computer Science, National University of Computer and Emerging Sciences (FAST-NUCES), Chiniot-Faisalabad
📅 2026

</div>

<br/>

---

## 📚 References

1. Zhang et al., *ByteTrack: Multi-Object Tracking by Associating Every Detection Box*, ECCV 2022 — [DOI](https://link.springer.com/chapter/10.1007/978-3-031-20047-2_1)
2. Wojke, Bewley & Paulus, *DeepSORT*, ICIP 2017 — [DOI](https://ieeexplore.ieee.org/document/8296962)
3. Sultani, Chen & Shah, *Real-World Anomaly Detection in Surveillance Videos*, CVPR 2018 — [Link](https://openaccess.thecvf.com/content_cvpr_2018/html/Sultani_Real-World_Anomaly_Detection_CVPR_2018_paper.html)
4. Luna et al., *Abandoned Object Detection in Video-Surveillance: Survey and Comparison*, Sensors 2018 — [DOI](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6308643/)
5. Park, Park & Joo, *Robust Detection of Abandoned Object for Smart Video Surveillance*, Sensors 2019 — [DOI](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6928649/)
6. Johnson, Douze & Jégou, *Billion-Scale Similarity Search with GPUs*, IEEE Trans. Big Data 2021 — [DOI](https://ieeexplore.ieee.org/document/8733051)

<br/>

---

<div align="center">

<sub>Built with EyeQ Tech as a Final Year Project · FAST-NUCES Chiniot-Faisalabad · 2026</sub>

</div>
