# mark-001-helix
**A modular, metadata-driven, cloud-scalable platform for processing Next-Generation Sequencing (NGS) data and building genomics analytics workflows.**

---

## 1. Project Overview

MARK-001 is a modular NGS data engineering and genomics analytics platform designed to process sequencing data, execute bioinformatics workflows, transform genomic outputs into structured datasets, and generate domain-specific analytical insights.

The platform follows a **local-first, cloud-scalable architecture**.

It allows developers and researchers to validate workflows on a local machine using small datasets before executing larger sequencing workloads in AWS.

Unlike traditional pipelines designed around a fixed set of bioinformatics tools or a single genomic application, MARK-001 uses:

- A modular architecture supporting multiple NGS analysis applications.
- A configurable tool-adapter framework.
- Metadata-driven workflow selection.
- Reusable processing and data transformation components.
- Nextflow-based bioinformatics workflow execution.
- Python-based business logic and orchestration interfaces.
- AWS Batch for scalable computational workloads.
- Databricks for structured genomic data engineering and analytics.
- Automated unit, integration, and end-to-end testing.

The platform will initially implement five major NGS analysis modules, with Trisomy 21 chromosome dosage analysis as an additional specialized application.

### Project Vision

Build a reusable genomics data platform where a sequencing data operator can submit sequencing files and sample metadata, and the platform automatically identifies the appropriate approved workflow, selects compatible tools, processes the data, and produces standardized analytical outputs.

---

## 2. Core Objectives

1. Build a reusable ingestion and processing framework for FASTQ sequencing data.
2. Support different NGS applications through independent analytical modules.
3. Allow multiple bioinformatics tools to be configured for compatible workflow stages.
4. Select workflows dynamically using sample, sequencing, and analysis metadata.
5. Separate bioinformatics processing from structured data engineering.
6. Validate business logic locally before executing large workloads in the cloud.
7. Implement automated testing throughout the development lifecycle.
8. Build a scalable AWS architecture for multi-sample and multi-GB sequencing workloads.
9. Produce structured genomic datasets suitable for downstream analytics.
10. Demonstrate real-world data engineering practices applicable to genomics and healthcare technology companies.

---

# 3. The Five Modular NGS Applications

MARK-001 will support five independent NGS analysis applications.

Each module will have its own scientific methodology, workflow configuration, compatible tools, input requirements, validation rules, and analytical outputs.

The modules will share common platform components wherever appropriate.

| Module | Application                       | Primary objective                                                  | Initial tools                                |
| ------ | --------------------------------- | ------------------------------------------------------------------ | -------------------------------------------- |
| 01     | Bacterial Whole Genome Sequencing | Analyze bacterial genomes and identify genomic variations          | FastQC, fastp, BWA-MEM2, SAMtools, FreeBayes |
| 02     | SNV & Indel Analysis              | Identify single-nucleotide variants and small insertions/deletions | BWA-MEM2, GATK, BCFtools, FreeBayes, VEP     |
| 03     | RNA Sequencing Analysis           | Analyze gene expression and transcript abundance                   | STAR, HISAT2, Salmon, featureCounts, DESeq2  |
| 04     | Copy Number Variation Analysis    | Identify genomic regions with copy-number gains and losses         | CNVkit, Control-FREEC, GATK gCNV             |
| 05     | Metagenomics Analysis             | Identify and quantify microorganisms in mixed biological samples   | Kraken2, Bracken, MetaPhlAn, Centrifuge      |

These are the five primary applications of the platform.

## Module 01 — Bacterial Whole Genome Sequencing (WGS)

**Purpose:** Process bacterial sequencing data to understand genomic composition, identify mutations, and generate genome-level analytical outputs.

This will be the first module implemented in MARK-001.

### Workflow

```text
Paired-End FASTQ
       |
       v
Data Ingestion
       |
       v
FASTQ Validation
       |
       v
Quality Control
       |
       v
Read Trimming
       |
       v
Reference Alignment
       |
       v
SAM/BAM Processing
       |
       v
Coverage Analysis
       |
       v
Variant Calling
       |
       v
Variant Annotation
       |
       v
Structured Data Transformation
       |
       v
Genomic Analytics
```

### Candidate Tools

| Processing stage    | Tools                        |
| ------------------- | ---------------------------- |
| Quality control     | FastQC                       |
| Read trimming       | fastp, Cutadapt, Trimmomatic |
| Alignment           | BWA-MEM2, Bowtie2, Minimap2  |
| BAM processing      | SAMtools, Picard             |
| Coverage analysis   | Mosdepth, BEDTools           |
| Variant calling     | FreeBayes, BCFtools          |
| Annotation          | SnpEff, Prokka, Bakta        |
| Assembly (optional) | SPAdes, Unicycler            |
| Assembly evaluation | QUAST                        |

### Initial Dataset

- Organism: *Escherichia coli*
- Reference genome: E. coli K-12
- Reference accession: `NC_000913.3`
- Sequencing data: Small paired-end FASTQ dataset.

### Expected Outputs

- FASTQ quality reports.
- Trimmed FASTQ files.
- Aligned BAM and BAI files.
- Coverage statistics.
- Variant call files (VCF).
- Annotated variants.
- Structured genomic metrics.

---

## Module 02 — SNV & Indel Analysis

**Purpose:** Identify small genomic variations by comparing sequencing reads against an appropriate reference genome.

### Variants Covered

**Single Nucleotide Variants (SNVs)**

A change in a single nucleotide at a particular genomic position.

**Insertions**

One or more nucleotides inserted into the genome.

**Deletions**

One or more nucleotides removed from the genome.

### Workflow

```text
FASTQ
  |
  v
Quality Control
  |
  v
Read Trimming
  |
  v
Reference Alignment
  |
  v
BAM Processing
  |
  v
Variant Calling
  |
  v
Variant Filtering
  |
  v
Variant Annotation
  |
  v
SNV / Indel Analytics
```

### Candidate Tools

| Stage             | Tools                                     |
| ----------------- | ----------------------------------------- |
| Alignment         | BWA-MEM2, Minimap2                        |
| BAM processing    | SAMtools, Picard                          |
| Variant calling   | GATK HaplotypeCaller, FreeBayes, BCFtools |
| Variant filtering | BCFtools                                  |
| Annotation        | Ensembl VEP, SnpEff                       |

### Expected Outputs

- SNV records.
- Insertion and deletion records.
- Genomic coordinates.
- Reference and alternate alleles.
- Variant quality metrics.
- Functional annotations.
- Variant summary statistics.

The selected variant caller must be appropriate for the organism, ploidy, assay, sequencing technology, and analysis objective.

---

## Module 03 — RNA Sequencing Analysis

**Purpose:** Analyze RNA sequencing data to quantify gene expression and understand differences in transcriptional activity.

Unlike DNA sequencing, RNA sequencing focuses on RNA-derived reads and their relationship to gene and transcript expression.

### Workflow

```text
RNA FASTQ
    |
    v
Quality Control
    |
    v
Read Trimming
    |
    v
Reference Alignment / Quantification
    |
    v
Transcript Quantification
    |
    v
Gene-Level Quantification
    |
    v
Expression Normalization
    |
    v
Differential Expression Analysis
    |
    v
Expression Analytics
```

### Candidate Tools

| Stage                     | Tools                |
| ------------------------- | -------------------- |
| Quality control           | FastQC               |
| Trimming                  | fastp, Cutadapt      |
| Alignment                 | STAR, HISAT2         |
| Transcript quantification | Salmon, Kallisto     |
| Gene quantification       | featureCounts, HTSeq |
| Differential expression   | DESeq2, edgeR        |

Alignment-based and alignment-free approaches will be supported through separate compatible workflow configurations.

### Expected Outputs

- Gene expression counts.
- Transcript abundance.
- Normalized expression values.
- Differentially expressed genes.
- Expression summary statistics.
- Gene-level analytical datasets.

---

## Module 04 — Copy Number Variation (CNV) Analysis

**Purpose:** Identify genomic regions that have gained or lost copies of DNA relative to an appropriate baseline.

CNV analysis is particularly relevant to cancer genomics, constitutional genomic variation, and chromosomal abnormalities.

### Workflow

```text
FASTQ / BAM
     |
     v
Quality Control
     |
     v
Alignment
     |
     v
Coverage Calculation
     |
     v
Coverage Normalization
     |
     v
Copy Number Estimation
     |
     v
Segmentation
     |
     v
CNV Annotation
     |
     v
CNV Analytics
```

### Candidate Tools

| Stage                 | Tools                                      |
| --------------------- | ------------------------------------------ |
| Alignment             | BWA-MEM2                                   |
| BAM processing        | SAMtools                                   |
| Coverage              | Mosdepth                                   |
| CNV analysis          | CNVkit, Control-FREEC                      |
| Advanced CNV analysis | GATK gCNV                                  |
| Annotation            | Ensembl VEP, relevant annotation resources |

### Expected Outputs

- Genomic region coverage.
- Normalized copy-number estimates.
- Copy-number gain and loss regions.
- Segmentation results.
- CNV summary statistics.

Different CNV tools have different assay, coverage, reference-panel, and normalization requirements. Tool selection must account for those requirements.

---

## Module 05 — Metagenomics Analysis

**Purpose:** Identify and quantify microorganisms present in a biological sample containing genetic material from multiple organisms.

Unlike conventional reference-based alignment workflows, many metagenomics workflows classify sequencing reads against reference databases.

### Workflow

```text
Metagenomic FASTQ
       |
       v
Quality Control
       |
       v
Read Trimming
       |
       v
Host Read Removal (optional)
       |
       v
Taxonomic Classification
       |
       v
Abundance Estimation
       |
       v
Taxonomic Profiling
       |
       v
Metagenomics Analytics
```

### Candidate Tools

| Stage                    | Tools               |
| ------------------------ | ------------------- |
| Quality control          | FastQC              |
| Trimming                 | fastp               |
| Taxonomic classification | Kraken2, Centrifuge |
| Abundance estimation     | Bracken             |
| Taxonomic profiling      | MetaPhlAn           |
| Visualization            | Krona               |
| Microbiome analysis      | QIIME 2             |

### Expected Outputs

- Classified sequencing reads.
- Taxonomic assignments.
- Species-level abundance.
- Genus-level abundance.
- Microbial composition summaries.
- Taxonomic diversity metrics.

Database versions and database provenance must be recorded because classification results depend heavily on the reference database used.

---

## 4. Additional Specialized Application — Trisomy 21 Analysis

Trisomy 21 analysis will be implemented as a specialized analytical application built on top of the shared platform.

It will not be treated as a sixth general-purpose NGS workflow.

### Objective

Investigate chromosome 21 dosage patterns using appropriate sequencing coverage and normalization methods.

In a typical research-oriented WGS approach, chromosome 21 coverage is evaluated relative to an appropriate genomic baseline and suitable controls.

### Conceptual Workflow

```text
Human WGS FASTQ
       |
       v
FASTQ Validation
       |
       v
Quality Control
       |
       v
Read Trimming
       |
       v
Alignment to GRCh38
       |
       v
BAM Processing
       |
       v
Chromosome-Level Coverage
       |
       v
GC / Mappability Bias Assessment
       |
       v
Coverage Normalization
       |
       v
Chromosome 21 Dosage Analysis
       |
       v
Statistical Evaluation
       |
       v
Research Report
```

### Analytical Outputs

- Chromosome-level coverage.
- Chromosome 21 coverage.
- Normalized chromosome 21 dosage.
- Comparison against reference chromosomes.
- Z-score or other appropriately validated statistical measures.
- Sample-level research summaries.

**Scientific limitation:** Chromosome 21 coverage alone is not sufficient to establish a clinical diagnosis. Reliable analysis requires suitable controls, assay-specific normalization, adequate sequencing depth, GC-content and mappability bias assessment, and validation against appropriate reference samples.

MARK-001 will initially demonstrate research-grade chromosome dosage analysis, not clinical diagnostic reporting.

---

# 5. Platform Architecture

MARK-001 follows a modular, layered architecture.

The architecture separates:

1. User interaction and metadata submission.
2. Workflow configuration and selection.
3. Shared sequencing data processing.
4. Bioinformatics tool execution.
5. Structured data engineering.
6. Domain-specific analytics.
7. Infrastructure and orchestration.

### High-Level Architecture

```text
                 USERS
                   |
       +-----------+-----------+
       |                       |
       v                       v
Sequencing Data Operator   Data Engineer
       |                       |
       v                       v
FASTQ Upload             Workflow Configuration
Metadata Submission      Tool Configuration
       |                       |
       +-----------+-----------+
                   |
                   v
       METADATA VALIDATION ENGINE
                   |
                   v
       WORKFLOW CONFIGURATION ENGINE
                   |
                   v
       WORKFLOW SELECTION ENGINE
                   |
                   v
       APPROVED WORKFLOW PROFILE
                   |
                   v
       NGS PROCESSING FRAMEWORK
                   |
       +-----------+-----------+
       |           |           |
       v           v           v
      QC        Trimming    Alignment /
                            Classification
       |           |           |
       +-----------+-----------+
                   |
                   v
           PROCESSING OUTPUTS
                   |
                   v
          SILVER DATA LAYER
                   |
                   v
       STRUCTURED DATA ENGINEERING
                   |
          +--------+--------+
          |                 |
          v                 v
      PySpark             DuckDB /
      Databricks          Local SQL
          |                 |
          +--------+--------+
                   |
                   v
             GOLD DATA LAYER
                   |
                   v
         ANALYTICAL APPLICATIONS
                   |
       +-----------+-----------+
       |           |           |
       v           v           v
    Bacterial    SNV /      RNA-seq
      WGS        Indel
       |
       +-----------+-----------+
       |           |           |
       v           v           v
      CNV     Metagenomics   Trisomy 21
                   |
                   v
           REPORTS / DASHBOARDS
```

The five primary NGS applications and Trisomy 21 analysis consume shared platform capabilities while retaining their own scientific workflows.

---

# 6. Metadata-Driven Workflow Selection

One of the key features of MARK-001 is its metadata-driven workflow selection engine.

The sequencing data operator should not need to understand individual bioinformatics tools such as BWA-MEM2, Bowtie2, FreeBayes, or STAR.

Instead, the operator provides sample and sequencing metadata.

The platform validates the metadata and selects an approved workflow configuration.

## 6.1 User Roles

### Sequencing Data Operator

Responsibilities:

- Upload FASTQ files.
- Enter sample metadata.
- Enter sequencing metadata.
- Select or describe the required analysis objective.
- Submit sequencing data for processing.
- Monitor processing status.
- View authorized processing summaries.

The operator does not select individual bioinformatics tools or configure infrastructure.

### Data Engineer

Responsibilities:

- Maintain approved workflow profiles.
- Configure tool adapters and parameters.
- Maintain metadata validation rules.
- Configure data transformation logic.
- Monitor pipeline execution.
- Manage approved Silver and Gold datasets.
- Maintain data quality checks.
- Optimize pipeline performance.

Raw sequencing and restricted patient information access should not be granted automatically as part of this role.

### Platform Administrator

Responsibilities:

- Manage infrastructure.
- Configure IAM and security policies.
- Manage cloud resources.
- Maintain access controls.
- Monitor infrastructure.
- Manage privileged operational access.

### Service Identities

Separate service identities will be used for:

- Workflow orchestration.
- AWS Batch execution.
- Databricks access to approved storage.
- Automated data processing.
- CI/CD deployment.

Human roles and service identities must remain separate.

## 6.2 Metadata Structure

The metadata model will contain three main categories.

**A. Sample Metadata**

| Field       | Description                 |
| ----------- | --------------------------- |
| sample_id   | Unique sample identifier    |
| organism    | Biological organism         |
| sample_type | Sample classification       |
| study_id    | Study or project identifier |

**B. Sequencing Metadata**

| Field                 | Description                             |
| --------------------- | --------------------------------------- |
| sequencing_platform   | Illumina, Oxford Nanopore, PacBio, etc. |
| sequencing_technology | Specific sequencing technology          |
| library_type          | WGS, RNA-seq, targeted sequencing, etc. |
| read_type             | Single-end or paired-end                |
| read_length           | Read length                             |
| sequencing_lane       | Sequencing lane identifier              |
| reference_genome      | Reference genome identifier             |

**C. Analysis Metadata**

| Field              | Description                                       |
| ------------------ | ------------------------------------------------- |
| analysis_type      | Bacterial WGS, RNA-seq, CNV, etc.                 |
| analysis_objective | Requested analytical outcome                      |
| workflow_profile   | Approved workflow profile, if explicitly selected |
| workflow_version   | Version of the selected workflow                  |

Some metadata may be inferred from validated input information, but inferred values must be distinguishable from operator-provided values.

## 6.3 Example Metadata

```json
{
  "sample_id": "SAMPLE001",
  "study_id": "STUDY001",
  "organism": "Escherichia coli",
  "sample_type": "bacterial_isolate",
  "sequencing_platform": "Illumina",
  "sequencing_technology": "Illumina_NextSeq",
  "library_type": "WGS",
  "read_type": "paired_end",
  "read_length": 150,
  "reference_genome": "E_COLI_K12",
  "analysis_type": "bacterial_wgs",
  "analysis_objective": "variant_analysis"
}
```

## 6.4 Workflow Selection Process

```text
FASTQ Upload
     |
     v
Metadata Submission
     |
     v
Metadata Validation
     |
     v
Compatibility Validation
     |
     v
Workflow Resolution
     |
     v
Approved Workflow Profile
     |
     v
Tool Configuration Resolution
     |
     v
Workflow Execution
     |
     v
Output Validation
```

### Example Workflow Resolution

| Metadata                          | Selected workflow             |
| --------------------------------- | ----------------------------- |
| Bacteria + WGS + Variant Analysis | Bacterial WGS                 |
| Human + WGS + SNV/Indel           | Human SNV/Indel               |
| Human + WGS + CNV                 | Human CNV                     |
| Human + RNA-seq                   | RNA-seq                       |
| Metagenomic Sample + Shotgun      | Metagenomics                  |
| Human + WGS + Trisomy 21          | Chromosome 21 Dosage Analysis |

The workflow engine must validate compatibility before execution.

For example, a tool configuration designed for short-read paired-end Illumina data should not automatically be used for long-read PacBio data.

Compatibility rules must account for:

- Organism.
- Sequencing technology.
- Read type.
- Library preparation.
- Reference genome.
- Ploidy.
- Assay characteristics.
- Analysis objective.
- Tool-specific input requirements.

---

# 7. Configurable NGS Tool Adapter Architecture

Another major feature of MARK-001 is its tool-agnostic processing architecture.

Traditional pipelines often hardcode individual tools into workflow logic.

MARK-001 will instead use a tool adapter and registry pattern.

This allows compatible tools to be selected through configuration without changing the core business logic.

## 7.1 Example

Consider the alignment stage.

The platform may support:

- BWA-MEM2.
- Bowtie2.
- Minimap2.

Instead of hardcoding BWA-MEM2 into the entire pipeline, the selected workflow configuration determines which compatible tool is executed.

### Example Configuration

```yaml
workflow:
  name: bacterial_wgs
  version: "1.0"

input:
  format: fastq
  compression: gzip
  read_type: paired_end

quality_control:
  tool: fastqc

trimming:
  tool: fastp
  parameters:
    qualified_quality_phred: 20
    length_required: 50

alignment:
  tool: bwa_mem2
  reference: E_COLI_K12
  parameters:
    threads: 2

bam_processing:
  tool: samtools

coverage:
  tool: mosdepth

variant_calling:
  tool: freebayes

annotation:
  tool: snpeff

execution:
  environment: local
  threads: 2
```

An alternative workflow configuration could select Bowtie2 instead of BWA-MEM2, provided the workflow is scientifically compatible.

## 7.2 Tool Adapter Interface

A common interface will be created for each processing category.

Conceptual example:

```python
from abc import ABC, abstractmethod


class AlignmentTool(ABC):

    @abstractmethod
    def validate_inputs(self, inputs):
        pass

    @abstractmethod
    def validate_parameters(self, parameters):
        pass

    @abstractmethod
    def build_command(self, config):
        pass

    @abstractmethod
    def execute(self, config):
        pass

    @abstractmethod
    def validate_outputs(self, outputs):
        pass

    @abstractmethod
    def collect_metadata(self, outputs):
        pass
```

Each tool implements this interface.

Example structure:

```text
tools/
    base.py
    registry.py

    quality_control/
        fastqc.py

    trimming/
        fastp.py
        cutadapt.py

    alignment/
        bwa_mem2.py
        bowtie2.py
        minimap2.py

    bam_processing/
        samtools.py
        picard.py

    coverage/
        mosdepth.py

    variant_calling/
        freebayes.py
        bcftools.py

    annotation/
        snpeff.py
```

## 7.3 Responsibilities of Tool Adapters

Each adapter should handle:

1. Input validation.
2. Parameter validation.
3. Command construction.
4. Process execution.
5. Exit-code handling.
6. Error handling.
7. Log collection.
8. Output validation.
9. Execution metadata generation.

The core platform should not need to know the internal command-line syntax of every tool.

## 7.4 Important Scientific Consideration

A common adapter interface does not mean all tools are scientifically interchangeable.

For example:

- BWA-MEM2 and Bowtie2 have different alignment capabilities and assumptions.
- STAR and HISAT2 are designed for RNA-seq alignment.
- Kraken2 performs taxonomic classification rather than conventional reference alignment.
- GATK and FreeBayes have different variant-calling assumptions.

Therefore, MARK-001 will use:

- Standardized interfaces.
- Tool-specific configurations.
- Compatibility validation.
- Workflow-specific input/output contracts.
- Version tracking.
- Tool benchmarking.

The platform will standardize execution and data contracts, not force different scientific methods to produce identical results.

## 7.5 Tool Benchmarking

MARK-001 will also support tool comparison.

Example alignment benchmark:

| Metric             | BWA-MEM2   | Bowtie2    |
| ------------------ | ---------- | ---------- |
| Execution time     | To measure | To measure |
| CPU utilization    | To measure | To measure |
| Peak memory        | To measure | To measure |
| Reads processed    | To measure | To measure |
| Mapping percentage | To measure | To measure |
| Output file size   | To measure | To measure |

Variant callers should be benchmarked using appropriate truth sets and metrics such as precision, recall, and concordance, rather than execution speed alone.

---

# 8. Data Architecture — Bronze, Silver and Gold

MARK-001 will follow a medallion-style data architecture.

Raw sequencing files and structured genomic datasets will be handled separately.

**Important:** FASTQ and BAM files will not be loaded into Spark DataFrames or converted into Parquet merely to fit the medallion architecture.

Bioinformatics tools will process sequencing files directly. Structured processing frameworks will handle the resulting metrics, metadata, coverage summaries, variants, and analytical datasets.

## Bronze Layer

Contains original ingested data.

Examples:

- Raw FASTQ files.
- R1 and R2 sequencing files.
- Input metadata.
- File checksums.
- Upload information.
- Ingestion validation results.

## Silver Layer

Contains processed and validated outputs.

Examples:

- FASTQ quality metrics.
- Trimming statistics.
- Alignment statistics.
- BAM processing metadata.
- Coverage metrics.
- Variant records.
- Taxonomic classification records.
- Gene expression counts.
- CNV results.

Large binary artifacts such as BAM files remain files in object storage. Structured information about those artifacts can be stored in tables.

## Gold Layer

Contains analytics-ready datasets.

Examples:

- Sample-level sequencing quality summaries.
- Genome coverage summaries.
- Variant statistics.
- Gene expression summaries.
- CNV summaries.
- Taxonomic abundance summaries.
- Chromosome-level coverage.
- Chromosome 21 dosage metrics.

### Example Data Flow

```text
FASTQ Files
    |
    v
BRONZE
    |
    v
Bioinformatics Processing
    |
    v
SILVER
    |
    v
Structured Data Transformations
    |
    v
GOLD
    |
    v
Analytics / Dashboards / Reports
```

---

# 9. Technology Stack

| Category            | Technology                   | Purpose                             |
| ------------------- | ---------------------------- | ----------------------------------- |
| Programming         | Python                       | Core platform logic                 |
| Programming         | Rust (optional/future)       | Performance-sensitive components    |
| Data processing     | PySpark                      | Structured genomic data processing  |
| Local analytics     | DuckDB                       | Local SQL analytics                 |
| Data storage        | Parquet                      | Structured datasets                 |
| Table format        | Delta Lake                   | Managed analytical datasets         |
| Workflow execution  | Nextflow                     | Bioinformatics workflow execution   |
| Local orchestration | Python CLI                   | Local pipeline execution            |
| Cloud orchestration | Apache Airflow / Amazon MWAA | Cloud workflow orchestration        |
| Compute             | AWS Batch                    | Large NGS workloads                 |
| Object storage      | Amazon S3                    | Sequencing and analytical storage   |
| Data engineering    | Databricks                   | Silver/Gold transformations         |
| Infrastructure      | Terraform                    | Infrastructure provisioning         |
| Containers          | Docker                       | Reproducible execution environments |
| Testing             | Pytest                       | Automated testing                   |
| Data validation     | Pandera / Great Expectations | Structured data quality             |
| CI/CD               | GitHub Actions               | Automated testing and deployment    |
| Monitoring          | CloudWatch                   | Cloud monitoring                    |
| Security            | AWS IAM, KMS                 | Access control and encryption       |

### Technology Responsibilities

**Python**

Core business logic, metadata validation, workflow selection, configuration management, tool registry, and processing interfaces.

**Rust**

Potential future use for performance-sensitive file parsing or custom processing components. Python remains the primary development language initially.

**Nextflow**

Executes bioinformatics workflows and manages process dependencies, execution environments, and resource requirements.

**Airflow / MWAA**

Coordinates the broader cloud pipeline, including ingestion, workflow submission, Databricks jobs, and downstream analytics.

**AWS Batch**

Runs compute-intensive sequencing tasks.

**Databricks**

Processes structured genomic datasets and builds Silver and Gold analytical tables.

**DuckDB**

Provides lightweight local SQL analytics without requiring a cloud environment.

---

# 10. Local-First and Cloud-Scalable Execution

MARK-001 will use the same core business logic in local and cloud environments.

Only the infrastructure and execution adapters will differ.

## Local Architecture

```text
Ubuntu Laptop
     |
     v
Local FASTQ Storage
     |
     v
Python Core Engine
     |
     v
Nextflow Local Executor
     |
     v
Installed NGS Tools
     |
     v
Local Silver / Gold
     |
     v
DuckDB / PySpark Local
```

Local equivalents:

| Cloud component | Local equivalent                             |
| --------------- | -------------------------------------------- |
| Amazon S3       | Local filesystem                             |
| AWS Batch       | Nextflow local executor                      |
| MWAA            | Python CLI / local workflow runner           |
| Databricks      | PySpark local mode                           |
| Databricks SQL  | DuckDB                                       |
| CloudWatch      | Local structured logs                        |
| AWS KMS / IAM   | Local development controls and configuration |

The local environment will be used to validate:

- Business logic.
- Metadata validation.
- Workflow selection.
- Tool configuration.
- Adapter behavior.
- Data contracts.
- File validation.
- Data transformations.
- Unit and integration tests.

Cloud-specific security, IAM, KMS, and storage permissions must be tested in AWS.

## AWS Architecture

```text
             USERS
               |
               v
        FASTQ UPLOAD
               |
               v
          AMAZON S3
            BRONZE
               |
               v
       METADATA VALIDATION
               |
               v
       AMAZON MWAA / AIRFLOW
               |
               v
        WORKFLOW ENGINE
               |
               v
        AWS BATCH + NEXTFLOW
               |
               v
       BIOINFORMATICS TOOLS
               |
               v
         AMAZON S3
           SILVER
               |
               v
          DATABRICKS
               |
               v
        PYSPARK / DELTA
               |
               v
         AMAZON S3
            GOLD
               |
               v
      DATABRICKS SQL / REPORTS
```

### AWS Services

| Service        | Responsibility                            |
| -------------- | ----------------------------------------- |
| Amazon S3      | Raw, processed and analytical storage     |
| AWS Batch      | NGS computational workloads               |
| Amazon MWAA    | Workflow orchestration                    |
| AWS IAM        | Access control                            |
| AWS KMS        | Encryption key management                 |
| AWS CloudWatch | Logs and monitoring                       |
| AWS CloudTrail | Audit history                             |
| AWS ECR        | Container image storage                   |
| AWS VPC        | Network isolation                         |
| Terraform      | Infrastructure provisioning               |
| Databricks     | Structured data engineering and analytics |

Databricks will be the primary structured data engineering platform. AWS Glue will not be used as the primary transformation engine.

---

# 11. Cloud Storage Design

Proposed S3 structure:

```text
mark001-bronze/
    raw/
        sample_id/
            R1.fastq.gz
            R2.fastq.gz
    metadata/
    checksums/
    ingestion_logs/

mark001-restricted/
    sample_mappings/
    restricted_metadata/

mark001-silver/
    quality_control/
    trimmed_reads/
    alignment/
    coverage/
    variants/
    expression/
    cnv/
    metagenomics/

mark001-gold/
    sample_summary/
    bacterial_wgs/
    snv_indel/
    rna_seq/
    cnv/
    metagenomics/
    trisomy_21/

mark001-reference/
    genomes/
    annotations/
    databases/
```

Actual bucket names will be environment-specific.

Raw sequencing data and restricted metadata will have separate access policies.

Genomic data itself can be sensitive and potentially identifying. Even when direct personal identifiers are removed, genomic information must not be treated as anonymous by default.

For the portfolio implementation, use public or synthetic data and pseudonymous sample identifiers.

---

# 12. Security and Access Control

Security will be implemented using role-based access control and separate service identities.

### Sequencing Data Operator

- Upload authorized FASTQ files.
- Submit sample metadata.
- View processing status.
- Access authorized summaries.
- No unrestricted raw-data listing, reading, modification, or deletion.

### Data Engineer

- Maintain workflow configurations.
- Configure approved tool adapters.
- Trigger approved workflows.
- Monitor processing status.
- Access authorized Silver and Gold datasets.
- No automatic access to restricted patient mappings or raw FASTQ.

### Platform Administrator

- Manage infrastructure.
- Manage IAM and KMS.
- Configure privileged access.
- Review audit logs.
- Perform controlled administrative operations.

### Service Roles

Separate IAM roles will be used for:

- MWAA execution.
- AWS Batch execution.
- Databricks storage access.
- CI/CD deployment.

Access to S3 and KMS must be restricted at the infrastructure level as well as through Databricks permissions.

Unity Catalog permissions alone are not sufficient if a user can directly access the underlying S3 objects.

---

# 13. Repository Structure

The repository will follow a modular structure.

```text
mark-001/
│
├── README.md
├── pyproject.toml
├── Makefile
├── .gitignore
├── .env.example
│
├── configs/
│   ├── environments/
│   │   ├── local.yaml
│   │   ├── dev.yaml
│   │   └── prod.yaml
│   │
│   ├── workflows/
│   │   ├── bacterial_wgs.yaml
│   │   ├── snv_indel.yaml
│   │   ├── rna_seq.yaml
│   │   ├── cnv.yaml
│   │   ├── metagenomics.yaml
│   │   └── trisomy_21.yaml
│   │
│   ├── tools/
│   │   ├── quality_control.yaml
│   │   ├── trimming.yaml
│   │   ├── alignment.yaml
│   │   └── variant_calling.yaml
│   │
│   └── reference_genomes.yaml
│
├── data/
│   ├── raw/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   ├── reference/
│   └── test_data/
│
├── src/
│   └── mark001/
│       │
│       ├── core/
│       │   ├── ingestion/
│       │   ├── validation/
│       │   ├── metadata/
│       │   ├── workflow_engine/
│       │   ├── quality_control/
│       │   ├── trimming/
│       │   ├── alignment/
│       │   ├── bam_processing/
│       │   ├── coverage/
│       │   └── tools/
│       │       ├── base.py
│       │       ├── registry.py
│       │       ├── quality_control/
│       │       ├── trimming/
│       │       ├── alignment/
│       │       ├── bam_processing/
│       │       ├── coverage/
│       │       ├── variant_calling/
│       │       └── annotation/
│       │
│       ├── modules/
│       │   ├── bacterial_wgs/
│       │   ├── snv_indel/
│       │   ├── rna_seq/
│       │   ├── cnv/
│       │   ├── metagenomics/
│       │   └── trisomy_21/
│       │
│       ├── processing/
│       │   ├── local/
│       │   └── cloud/
│       │
│       ├── transformations/
│       │   ├── bronze/
│       │   ├── silver/
│       │   └── gold/
│       │
│       ├── analytics/
│       │   ├── common/
│       │   └── reports/
│       │
│       └── common/
│           ├── config.py
│           ├── logging.py
│           ├── exceptions.py
│           └── constants.py
│
├── workflows/
│   └── nextflow/
│       ├── main.nf
│       ├── nextflow.config
│       ├── modules/
│       └── subworkflows/
│
├── orchestration/
│   ├── local/
│   │   └── run_pipeline.py
│   └── airflow/
│       └── dags/
│
├── databricks/
│   ├── notebooks/
│   │   ├── bronze/
│   │   ├── silver/
│   │   └── gold/
│   └── jobs/
│
├── infrastructure/
│   └── terraform/
│       ├── modules/
│       │   ├── s3/
│       │   ├── iam/
│       │   ├── kms/
│       │   ├── batch/
│       │   ├── mwaa/
│       │   └── databricks/
│       │
│       └── environments/
│           ├── dev/
│           └── prod/
│
├── containers/
│   ├── base/
│   ├── bacterial_wgs/
│   └── Dockerfile
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── end_to_end/
│   ├── fixtures/
│   └── sample_data/
│
├── scripts/
│   ├── generate_synthetic_fastq.py
│   ├── download_test_data.py
│   └── validate_environment.sh
│
└── docs/
    ├── architecture.md
    ├── data_dictionary.md
    ├── workflow_engine.md
    ├── tool_adapters.md
    ├── security.md
    └── scientific_methodology.md
```

This structure is the target architecture. Directories will be introduced progressively as their corresponding components are implemented.

---

# 14. Testing Strategy

Testing is a core part of MARK-001, not an optional activity.

The platform will use three levels of automated testing.

## Unit Tests

Test individual components independently.

Examples:

- FASTQ parser.
- FASTQ validation.
- Metadata validation.
- Workflow selection.
- Tool registry.
- Tool configuration validation.
- Output metadata generation.
- Data transformation functions.

## Integration Tests

Test interactions between components.

Examples:

- FASTQ ingestion and checksum generation.
- Metadata submission and workflow resolution.
- Tool adapter execution.
- Nextflow process execution.
- BAM output validation.
- Coverage metric generation.
- Silver dataset creation.

## End-to-End Tests

Execute a complete small sequencing workflow.

Example:

```text
Synthetic FASTQ
      |
      v
Ingestion
      |
      v
Metadata Validation
      |
      v
Workflow Selection
      |
      v
FastQC
      |
      v
fastp
      |
      v
Alignment
      |
      v
BAM Processing
      |
      v
Coverage
      |
      v
Structured Data
      |
      v
Gold Analytics
```

### Testing Technologies

- Pytest.
- Pytest fixtures.
- Mocking.
- Temporary directories.
- Synthetic FASTQ generation.
- Small reference datasets.
- Data contract validation.

Every new core component should have relevant unit tests before it is integrated into the larger pipeline.

Scientific correctness will also require biological validation datasets and appropriate truth sets. Passing software tests does not establish scientific validity.

---

# 15. Development Environment

Initial development will happen on a local Ubuntu machine.

### Current Development Hardware

| Component | Specification       |
| --------- | ------------------- |
| OS        | Ubuntu 24.04 LTS    |
| Processor | Intel Core i3-7020U |
| CPU       | 2 cores / 4 threads |
| RAM       | 8 GB                |
| Storage   | 256 GB              |

This machine is suitable for initial development and small-scale testing.

### Suitable Local Workloads

- Synthetic FASTQ generation.
- FASTQ parsing and validation.
- File checksum generation.
- Metadata validation.
- Workflow selection.
- Unit and integration tests.
- FastQC on small datasets.
- fastp on small datasets.
- Small bacterial WGS examples.
- Small reference alignment.
- SAMtools operations on small BAM files.
- DuckDB analytics.
- Small PySpark transformations.
- Nextflow local execution.

### Workloads Better Suited to AWS

- Large human WGS datasets.
- Multi-sample alignment.
- Multi-GB paired-end FASTQ processing.
- Large-scale RNA-seq.
- High-depth CNV analysis.
- Large metagenomics databases.
- Concurrent processing of many samples.

A compressed FASTQ file can expand substantially during processing. Actual requirements depend on read length, compression, sequencing depth, and intermediate outputs.

A 1 GB FASTQ input should not be assumed to require only 1 GB of working storage.

### Local Resource Management

Initially:

- Limit NGS tool threads to 1–2.
- Limit DuckDB memory to approximately 1–2 GB.
- Use constrained PySpark local mode.
- Avoid running multiple memory-intensive services simultaneously.
- Avoid starting the full Airflow, Docker, PySpark, and bioinformatics stack together.
- Download small datasets first and inspect storage requirements.

The initial goal is to validate business logic, not to execute complete human WGS workloads on the laptop.

---

# 16. Dataset Acquisition Strategy

MARK-001 will follow a staged dataset strategy.

## Stage 1 — Synthetic FASTQ

Generate synthetic paired-end FASTQ files.

Initial target:

- 10,000–50,000 read pairs.
- Controlled read quality.
- Different quality score distributions.
- Configurable read lengths.
- Synthetic sample metadata.

Purpose:

- Test FASTQ parsing.
- Test validation logic.
- Test metadata-driven workflows.
- Test tool adapters.
- Test pipeline execution.

Synthetic data is ideal for software testing, but it does not replace biological validation.

## Stage 2 — Small Bacterial WGS

Use a small *E. coli* dataset.

Purpose:

- Execute real quality control.
- Perform trimming.
- Align reads to a reference.
- Generate BAM files.
- Calculate coverage.
- Perform variant analysis.

This will be the first real sequencing workflow implemented end to end.

## Stage 3 — Human WGS

Introduce small human sequencing datasets and appropriate reference resources.

Purpose:

- Test human reference alignment.
- Evaluate chromosome-level coverage.
- Prepare the infrastructure for CNV and chromosome dosage analysis.

## Stage 4 — Specialized Datasets

Introduce separate datasets for:

- SNV and Indel analysis.
- RNA-seq.
- CNV.
- Metagenomics.
- Trisomy 21 chromosome dosage analysis.

Each dataset must match the scientific and technical requirements of its corresponding workflow.

### Potential Data Sources

- European Nucleotide Archive (ENA).
- NCBI Sequence Read Archive (SRA).
- Public research datasets.
- Synthetic sequencing data.

Download small subsets initially. Inspect file sizes and temporary storage requirements before downloading larger datasets.

---

# 17. Workflow Orchestration Strategy

MARK-001 will use different orchestration components for different responsibilities.

### Nextflow

Responsible for bioinformatics workflow execution.

It will manage:

- Process dependencies.
- Tool execution.
- Input/output channels.
- Containerized tools.
- Resource allocation.
- Local execution.
- Cloud execution profiles.

### Python CLI

Responsible for local platform-level execution.

It will manage:

- Metadata submission.
- Configuration loading.
- Workflow selection.
- Compatibility validation.
- Nextflow invocation.
- Output validation.
- Local execution status.

### Apache Airflow / Amazon MWAA

Responsible for cloud-level orchestration.

Proposed DAGs:

```text
bronze_ingestion_validation
silver_genomic_processing
gold_chromosome_analysis
mark001_master_pipeline
```

Airflow will coordinate:

- Ingestion validation.
- AWS Batch job submission.
- Nextflow workflow execution.
- Databricks job execution.
- Dataset availability checks.
- Failure handling.
- Pipeline monitoring.

Nextflow will execute the bioinformatics workflow; Airflow will coordinate the broader platform pipeline.

---

# 18. CI/CD Strategy

GitHub Actions will be used for automated validation.

### Pull Request Checks

1. Python linting.
2. Formatting checks.
3. Unit tests.
4. Integration tests where practical.
5. Configuration validation.
6. Docker build validation.
7. Nextflow syntax checks.
8. Terraform formatting.
9. Terraform validation.
10. Security and dependency checks.

### Deployment

```text
Developer Commit
      |
      v
GitHub Repository
      |
      v
GitHub Actions
      |
      v
Automated Tests
      |
      v
Docker Build
      |
      v
Container Registry
      |
      v
Terraform Deployment
      |
      v
AWS Infrastructure
```

Deployment permissions should use appropriately scoped identities and secure credentials.

---

# 19. Development Roadmap

The project will be implemented incrementally.

The objective is to build a working platform before adding every possible bioinformatics tool or cloud service.

| Phase | Scope                              | Expected result                         |
| ----- | ---------------------------------- | --------------------------------------- |
| 1     | Repository and environment setup   | Working development environment         |
| 2     | FASTQ ingestion and validation     | Reliable file ingestion                 |
| 3     | Metadata model and validation      | Validated sample metadata               |
| 4     | Workflow configuration engine      | Metadata-driven workflow resolution     |
| 5     | Tool adapter framework             | Configurable tool execution             |
| 6     | Synthetic FASTQ testing            | Tested core business logic              |
| 7     | Bacterial WGS module               | First complete NGS application          |
| 8     | Bronze/Silver/Gold transformations | Structured genomic datasets             |
| 9     | DuckDB and PySpark integration     | Local analytics                         |
| 10    | Nextflow integration               | Reproducible bioinformatics execution   |
| 11    | Additional NGS modules             | SNV/Indel, RNA-seq, CNV, metagenomics   |
| 12    | Trisomy 21 module                  | Chromosome 21 dosage analysis           |
| 13    | AWS infrastructure                 | Cloud storage and compute               |
| 14    | MWAA and AWS Batch                 | Cloud orchestration and execution       |
| 15    | Databricks integration             | Cloud-scale structured data engineering |
| 16    | CI/CD and monitoring               | Automated deployment and operations     |

### Recommended Implementation Order

**First priority: Build the shared platform foundation.**

Implement:

- FASTQ ingestion.
- Metadata validation.
- Workflow configuration.
- Workflow selection.
- Tool registry.
- Tool adapters.
- Unit tests.

**Second priority: Complete Bacterial WGS.**

Use a small E. coli dataset to validate the entire platform.

**Third priority: Implement the other four NGS modules.**

Build each as an independent application using shared platform components.

**Fourth priority: Implement Trisomy 21 analysis.**

Introduce human WGS, chromosome coverage normalization, and dosage analysis.

**Fifth priority: Build the AWS architecture.**

Move computational workloads to AWS Batch, orchestration to MWAA, and structured transformations to Databricks.

---

# 20. Key Engineering Principles

MARK-001 will follow these architectural principles.

1. **Modularity:** Each NGS application must remain independently maintainable.
2. **Reusability:** Common processing components should be shared.
3. **Configuration-driven execution:** Tool selection and parameters must be configurable.
4. **Metadata-driven workflows:** Sample metadata determines compatible approved workflows.
5. **Scientific compatibility:** Different tools and workflows must respect their scientific assumptions.
6. **Local-first development:** Business logic must be testable without AWS.
7. **Cloud scalability:** Infrastructure adapters must support large-scale execution.
8. **Separation of concerns:** Bioinformatics execution and structured data engineering remain separate.
9. **Data quality:** Validate inputs, intermediate outputs, and analytical datasets.
10. **Testability:** Build automated tests alongside core functionality.
11. **Reproducibility:** Record tool versions, reference versions, parameters, and workflow versions.
12. **Security:** Apply least-privilege access and protect genomic information.
13. **Observability:** Maintain execution logs, processing metrics, and failure information.
14. **Extensibility:** New tools and NGS applications should be added without rewriting the core platform.

---

# 21. What Makes MARK-001 Different?

MARK-001 is not simply a collection of bioinformatics scripts.

It combines bioinformatics processing with modern data engineering and cloud architecture.

The major engineering capabilities demonstrated by this project include:

- Designing a reusable genomics data platform.
- Building a metadata-driven workflow engine.
- Developing configurable bioinformatics tool adapters.
- Managing multiple NGS applications through a common architecture.
- Processing large sequencing files using specialized bioinformatics tools.
- Building Bronze, Silver, and Gold genomic data layers.
- Using PySpark and Databricks for structured genomic data engineering.
- Implementing local and cloud execution environments.
- Orchestrating workflows using Nextflow and Airflow.
- Provisioning infrastructure using Terraform.
- Implementing security and role-based access control.
- Building automated testing and CI/CD pipelines.
- Creating research-oriented genomic analytical applications.

The platform is designed to demonstrate the intersection of:

**Data Engineering + Bioinformatics + Cloud Computing + Genomics Analytics**

---

# 22. Future Enhancements

Potential future capabilities include:

- Long-read sequencing workflows for PacBio and Oxford Nanopore.
- Germline and somatic variant analysis.
- Cancer genomics analytics.
- Multi-omics integration.
- Advanced genomic annotation.
- Workflow performance benchmarking.
- Reference genome and database version management.
- Multi-sample cohort analysis.
- Interactive genomics dashboards.
- Workflow execution APIs.
- Sample-level audit trails.
- Automated data lineage.
- Cost and resource optimization.
- Additional bioinformatics tool integrations.

---

# 23. Project Status

| Component                       | Status   |
| ------------------------------- | -------- |
| Project architecture            | Designed |
| Modular NGS applications        | Defined  |
| Metadata-driven workflow design | Defined  |
| Tool adapter architecture       | Designed |
| Local-first execution strategy  | Designed |
| Cloud architecture              | Designed |
| Repository structure            | Proposed |
| FASTQ ingestion                 | Pending  |
| Metadata validation             | Pending  |
| Workflow engine                 | Pending  |
| Tool registry and adapters      | Pending  |
| Bacterial WGS                   | Pending  |
| SNV/Indel                       | Pending  |
| RNA-seq                         | Pending  |
| CNV                             | Pending  |
| Metagenomics                    | Pending  |
| Trisomy 21                      | Pending  |
| AWS infrastructure              | Pending  |
| Databricks integration          | Pending  |
| CI/CD                           | Pending  |

---

## 24. Final Project Goal

The final goal of MARK-001 is to build a production-inspired, modular NGS data engineering platform that can accept sequencing data, understand its metadata, resolve an appropriate scientific workflow, execute compatible bioinformatics tools, transform the resulting data into structured datasets, and generate domain-specific genomic analytics.

The platform should support local development with small sequencing datasets and scalable cloud execution for large sequencing workloads.

**MARK-001 — One platform. Five modular NGS applications. Multiple bioinformatics tools. One reusable data engineering architecture.**
