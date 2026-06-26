<<<<<<< HEAD
<div align="center">
  
# Business Intelligence Dashboard for Inflation and Cost‑of‑Living Analysis in Ethiopia
### Metric Minds Group

### *Abenezer Habtamu Ewnetu , Andualem Ayalew Mezegebu, Mahlet Girma Gebremariam, Yabets Simon Anshebo, Yared Ayele Desalegn, and Yakobe Shewa Wodi*

### School of Information Technology, Master of Science in Information Technology 
### (Data Analytics and Business Intelligence Stream)
### MSIT 719 Capstone 

### Advisor: Dr. Isubalew Daba Ayana
</div>

### ABSTRACT

Amidst a global landscape of economic uncertainty, Ethiopia has faced significant macroeconomic volatility, with inflation rates fluctuating from a peak of 28.7% in 2024 to a managed 9.7% by late 2025. This project addresses a critical systemic gap: while the Ethiopian Statistical Service and National Bank provide essential Consumer Price Index (CPI) data, the dissemination of this information remains locked in fragmented, static, and non-interactive formats. This "analytical barrier" results in a significant time-to-insight gap, typically 2-4 weeks of manual data extraction and cleaning; preventing policymakers, researchers, and citizens from identifying regional inflation hotspots or sector-specific price surges in a timely manner.

To bridge this technological divide, this capstone project designs and develops a centralized Business Intelligence (BI) dashboard aimed at modernizing economic data consumption. The methodology follows a rigorous data engineering lifecycle, utilizing Python (Pandas 2.0+, pdfplumber for PDF extraction, pandera for data validation) for the automated Extraction, Transformation, and Loading (ETL) of secondary datasets from national and international repositories, and SQL (PostgreSQL) for structured data modeling using a Star Schema dimensional model. The final implementation leverages Power BI to deliver a multi-dimensional visualization layer, enabling granular comparative analysis across Ethiopia's regional states and expenditure categories.

The findings demonstrate that transitioning from manual, report-based dissemination to an automated BI framework enhances data transparency and facilitates proactive economic monitoring. By aligning with the national strategic pillars of the Digital Ethiopia 2025 Strategy and the Home Grown Economic Reform Agenda (HGER 2.0), this project provides a scalable template for data-driven governance. Ultimately, the system evaluated using the DeLone and McLean IS Success Model with operationalized metrics for information quality, system quality, user satisfaction, and net benefits empowers stakeholders with interactive insights necessary to mitigate the impact of rising living costs and supports evidence-based financial planning at both the institutional and household levels.

Keywords: Business Intelligence, Inflation Dynamics, Ethiopia, Data Engineering, Decision Support Systems, Consumer Price Index, Data-Driven Governance.

## Getting Started
To get started with the project you need to install git and docker desktop on your computer as prerequisite. You can refer the links below for more information:

* Install Git -> https://git-scm.com/install/windows

* Install Docker Desktop on Windows -> https://docs.docker.com/desktop/setup/install/windows-install/

#### Step 1: Clone the repository

Clone the project source code from <em>inflation-and-cost-of-living-bi</em> GitHub repository.

```git clone https://github.com/andualem15/inflation-and-cost-of-living-bi.git```

This will create a project directory inflation-and-cost-of-living-bi with its source code.

#### Step 2: Running the code in docker
To eliminate the problem associated with development environment and dependencies, the project is shipped with docker container. Therefore, before running the source code you make sure your docker desktop is installed and running.  
Go to the source directory

```cd inflation-and-cost-of-living-bi```

Once you are in the project source directory run this command

```docker compose up -d```

#### Step 3: Running Sub Module
For a production environment the step 1 and 2 would be enough, for development we may need to run specific sub modules like ess_web_scrap_uploads.py module to test/debug it. This module is to scrap the ESS website https://ess.gov.et/wp-content/uploads/ for inflation report, it iterate for the available/uploaded files in the website and filter only the PDF file with “inflation” in its name and collect them on the inflationReportPdfs dataframe for further processing. The module also print the inflationReportPdfs dataframe when it finishes scraping.  To achieve this, we need to bash into the container running in the docker desktop and run python script.

First to need to get the container id for our container running on the desktop 

```docker ps  --no-trunc```

This command will list all running containers without truncating the information’s. from the list select one of the container id   35194d8c63efed36f9b7e88e8e690424c29041d1a2da871218d4a541151bad2d with image name apache/airflow:3.2.2. Note that the container id will be different from this when you run it.

Then run docker exec -it [container_id] bash for inter into the terminal of the container in the docker.

```docker exec -it 35194d8c63efed36f9b7e88e8e690424c29041d1a2da871218d4a541151bad2d bash```

After this you will entre to the bash terminal 

```default@35194d8c63ef:/opt/airflow$```

The next step is to run the python script ess_web_scrap_uploads.py that is located the project i.e dags/scripts directory.

```python dags/scripts/ ess_web_scrap_uploads.py```

Then we can see the output like this

```
    Year Month                                           PDF Link
0   2024    11  https://ess.gov.et/wp-content/uploads/2024/11/...
1   2024    12  https://ess.gov.et/wp-content/uploads/2024/12/...
2   2025    01  https://ess.gov.et/wp-content/uploads/2025/01/...
3   2025    01  https://ess.gov.et/wp-content/uploads/2025/01/...
4   2025    02  https://ess.gov.et/wp-content/uploads/2025/02/...
5   2025    03  https://ess.gov.et/wp-content/uploads/2025/03/...
6   2025    03  https://ess.gov.et/wp-content/uploads/2025/03/...
7   2025    05  https://ess.gov.et/wp-content/uploads/2025/05/...
8   2025    06  https://ess.gov.et/wp-content/uploads/2025/06/...
9   2025    08  https://ess.gov.et/wp-content/uploads/2025/08/...
10  2025    09  https://ess.gov.et/wp-content/uploads/2025/09/...
11  2025    10  https://ess.gov.et/wp-content/uploads/2025/10/...
12  2025    11  https://ess.gov.et/wp-content/uploads/2025/11/...
13  2025    12  https://ess.gov.et/wp-content/uploads/2025/12/...
14  2026    01  https://ess.gov.et/wp-content/uploads/2026/01/...
15  2026    01  https://ess.gov.et/wp-content/uploads/2026/01/...
16  2026    02  https://ess.gov.et/wp-content/uploads/2026/02/...
17  2026    03  https://ess.gov.et/wp-content/uploads/2026/03/...
18  2026    04  https://ess.gov.et/wp-content/uploads/2026/04/...
19  2026    05  https://ess.gov.et/wp-content/uploads/2026/05/...
default@35194d8c63ef:/opt/airflow$
```




=======
# inflation-and-cost-of-living
Analysis of inflation trends and cost of living data
>>>>>>> ab5412c95e52da2af8c6d666678eb37a7da2bc50
