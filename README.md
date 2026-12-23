# MARK-001-HELIX

### Modular NGS Data Engineering & Genomics Analytics Platform

**Build. Sequence. Analyze.**

MARK-001-HELIX is a modular, metadata-driven platform for ingesting and
processing Next-Generation Sequencing (NGS) data. It is being developed
with a local-first approach, with an architecture that can scale to
AWS-based processing and orchestration.

The initial engineering focus is reliable, scalable FASTQ ingestion. The
broader platform is intended to support multiple NGS workflows through
configurable modules rather than hard-coding the pipeline around a
single genomic analysis.

------------------------------------------------------------------------

## Project goals

-   Ingest large molecular sequencing datasets, including FASTQ files
    packaged in ZIP archives.
-   Process large FASTQ inputs without loading entire files into driver
    memory.
-   Use Apache Spark for distributed file and record processing.
-   Keep file-level metadata separate from record-level sequencing data.
-   Validate sequencing records and produce reproducible ingestion
    results.
-   Orchestrate the complete ingestion application as a single workflow
    task.
-   Build modular, testable Python code with pytest.
-   Provide a path from local development to AWS deployment.
-   Establish a foundation for downstream genomic analytics.

## Planned NGS modules

The platform is intended to support these workflows:

  -----------------------------------------------------------------------
  Module                              Purpose
  ----------------------------------- -----------------------------------
  Bacterial whole-genome sequencing   Process bacterial sequencing
  (WGS)                               datasets and support genome-level
                                      analysis.

  SNV and indel analysis              Identify and analyse
                                      single-nucleotide variants and
                                      small insertions/deletions.

  RNA sequencing (RNA-seq)            Support gene-expression analysis
                                      from RNA sequencing data.

  Copy number variation (CNV)         Support detection and analysis of
                                      copy-number changes.

  Metagenomics                        Analyse sequencing data originating
                                      from microbial communities.
  -----------------------------------------------------------------------

The architecture should also allow future workflows such as trisomy 21
analysis, cancer genomics, long-read sequencing and multi-omics.

------------------------------------------------------------------------

## Architecture

### High-level workflow

``` text
                  Molecular Data Upload
                           |
                           v
                     ZIP Archive
                           |
                           v
                  Archive Extraction
                           |
                           v
                  FASTQ File Discovery
                           |
                 +---------+----------+
                 |                    |
                 v                    v
          File Metadata DF      FASTQ Record Reader
                 |                    |
                 |                    v
                 |              Record Validation
                 |                    |
                 |                    v
                 |             Record-level Results
                 |                    |
                 +---------+----------+
                           |
                     UUID-based join
                           |
                           v
                 Ingestion Aggregation
                           |
                           v
                  Final Ingestion Output
                           |
                           v
                  Downstream NGS Workflow
```

### Orchestration boundary

The intended orchestration design uses an AWS Airflow DAG to coordinate
coarse-grained workflow stages. The complete FASTQ ingestion process
runs as **one Spark application launched by one Airflow task**.

Inside that application, separate Python modules implement file
discovery, metadata extraction, FASTQ parsing, validation and
aggregation. DataFrames remain inside the same Spark application and are
passed between functions. They are not passed through Airflow XCom or
serialized between separate Airflow tasks.

This avoids creating an Airflow task for every DataFrame transformation
and avoids writing intermediate DataFrames to object storage solely to
move them between tasks.

Airflow should pass lightweight references and parameters, such as an
ingestion ID, input S3 location and configuration. It should not pass
DataFrames.

### File-level metadata and record-level data

The ingestion application maintains two logically separate datasets.

**1. File metadata**

One row per discovered FASTQ file. Metadata is extracted from the
filename and file properties.

Example fields:

  -----------------------------------------------------------------------
  Field                               Description
  ----------------------------------- -----------------------------------
  `ingestion_id`                      UUID identifying the FASTQ file
                                      within the ingestion run.

  `file_name`                         FASTQ filename.

  `file_path`                         Source location of the FASTQ file.

  `file_format`                       FASTQ or FQ.

  `compression`                       Compression type, if applicable.

  `file_size_bytes`                   File size in bytes.

  `sample_name`                       Sample identifier parsed from the
                                      filename.

  `sample_number`                     Optional sample number.

  `lane`                              Sequencing lane, when present.

  `read_type`                         Read identifier, such as R1 or R2.

  `chunk_number`                      Chunk identifier, when present.
  -----------------------------------------------------------------------

**2. FASTQ record results**

One row per parsed sequencing record, associated with its source file
through `ingestion_id`.

Example fields:

  Field                 Description
  --------------------- -----------------------------------------
  `ingestion_id`        UUID of the source FASTQ file.
  `record_number`       Record position within the source file.
  `header`              Read identifier.
  `sequence`            Nucleotide sequence.
  `quality`             ASCII-encoded base quality string.
  `is_valid`            Whether the record passed validation.
  `validation_errors`   Validation errors, if any.

The UUID is created once during file discovery and reused throughout the
Spark application. It must not be independently regenerated in separate
transformations.

When file metadata is required alongside record-level results, the
datasets can be joined using `ingestion_id`. For file-level reporting,
record validation should first be aggregated by `ingestion_id`; this
avoids joining file metadata to every read unnecessarily.

------------------------------------------------------------------------

## FASTQ ingestion design

### Supported input contract

The initial Spark ingestion implementation targets **four-line FASTQ
records**:

``` text
@READ_ID
ACGTACGT
+
FFFFFFFF
```

Each record consists of:

1.  Header line beginning with `@`.
2.  Nucleotide sequence line.
3.  Separator line beginning with `+`.
4.  Quality string line.

This is an explicit input-layout constraint for the initial
implementation. FASTQ also permits wrapped sequence and quality lines,
but wrapped records are outside the first Spark reader's supported
contract. A valid wrapped file should be reported as an unsupported
layout rather than incorrectly described as corrupt.

The input contract must be checked before relying on four-line grouping.
A Spark text reader does not automatically understand FASTQ record
boundaries, and file partitions can begin or end in the middle of a
record. The implementation must therefore use record-aware input
handling or safe record-aligned splitting. It must not assume that
arbitrary Spark text partitions start at a FASTQ header.

### Validation rules

The initial record-level validation includes:

-   Header is present and begins with `@`.
-   Sequence is nonempty and contains supported nucleotide symbols.
-   Separator line begins with `+`.
-   Quality string is nonempty and contains supported printable quality
    characters.
-   Sequence and quality lengths are equal.

The parser is responsible for reading the record structure. The
validator is responsible for checking record content and reporting
validation errors.

### Distributed processing strategy

The first Spark implementation should distribute work across FASTQ
files. Each Spark task processes its assigned file in a streaming,
record-aware manner and emits record-level results or validation
summaries.

This is a practical starting point when an archive contains multiple
FASTQ files, such as paired-end R1/R2 files from multiple samples.

A single very large FASTQ file will not become parallel merely because
it is processed by Spark. Parallelising within one file requires safe
record-aligned splitting. That optimisation can be introduced and
benchmarked separately.

Avoid loading an entire multi-hundred-megabyte or multi-gigabyte FASTQ
file into a Python string or collecting all records on the Spark driver.
Avoid using `wholeTextFiles()` for large FASTQ inputs.

------------------------------------------------------------------------

## Ingestion application structure

The ingestion application is modular in code but executes as one Spark
application.

``` text
apps/
└── ingestion/
    ├── src/
    │   ├── main.py
    │   ├── spark/
    │   │   ├── spark_session.py
    │   │   ├── fastq_reader.py
    │   │   ├── fastq_validator.py
    │   │   ├── metadata_extractor.py
    │   │   ├── ingestion_aggregator.py
    │   │   └── spark_ingestion.py
    │   └── models/
    │       ├── ingestion_metadata.py
    │       └── ingestion_result.py
    └── test/
        └── ingestion/
            ├── test_fastq_reader.py
            ├── test_fastq_validator.py
            ├── test_metadata_extractor.py
            └── test_spark_ingestion.py
```

  -----------------------------------------------------------------------
  Module                              Responsibility
  ----------------------------------- -----------------------------------
  `main.py`                           Application entry point. Reads
                                      runtime configuration and invokes
                                      the ingestion workflow.

  `spark_session.py`                  Creates and configures the Spark
                                      session.

  `fastq_reader.py`                   Reads FASTQ files as record-aware
                                      input and produces a Spark
                                      DataFrame.

  `fastq_validator.py`                Applies record-level structural and
                                      content validation.

  `metadata_extractor.py`             Discovers file properties and
                                      parses filename metadata into a
                                      file-level DataFrame.

  `ingestion_aggregator.py`           Aggregates record counts and
                                      validation outcomes by
                                      `ingestion_id`.

  `spark_ingestion.py`                Coordinates the complete ingestion
                                      application and final outputs.

  `ingestion_metadata.py`             Defines the file-level metadata
                                      model.

  `ingestion_result.py`               Defines ingestion summary and
                                      status models.
  -----------------------------------------------------------------------

The exact module implementation may evolve, but the separation of
responsibilities should remain.

------------------------------------------------------------------------

## Technology stack

  -----------------------------------------------------------------------
  Area                                Technology
  ----------------------------------- -----------------------------------
  Language                            Python

  Distributed processing              Apache Spark / PySpark

  FASTQ reference parser              Biopython (for reference testing
                                      and comparison where useful)

  Workflow orchestration              Apache Airflow / AWS-managed
                                      Airflow

  Cloud object storage                Amazon S3

  Cloud processing                    AWS Spark execution environment (to
                                      be selected during deployment
                                      design)

  Infrastructure as code              Terraform

  Unit testing                        pytest

  Version control                     Git and GitHub
  -----------------------------------------------------------------------

The project avoids using pandas to load or process FASTQ data. Large
sequencing files should be processed through streaming and distributed
execution patterns.

------------------------------------------------------------------------

## Local development

The project is developed locally on Ubuntu before moving large workloads
to AWS. Local development is intended for small test datasets, parser
correctness, unit tests and initial performance experiments.

### Prerequisites

-   Ubuntu or another supported Linux distribution
-   Python environment manager (Conda or Miniforge)
-   Java runtime compatible with the selected Spark version
-   PySpark
-   pytest
-   PyCharm or another Python IDE
-   Git

### Environment setup

Create and activate a dedicated environment. For example:

``` bash
conda create -n helix python=3.12 -y
conda activate helix
```

Install the dependencies selected for the project:

``` bash
pip install pyspark pytest biopython
```

Confirm that Python and Spark can be imported:

``` bash
python -c "import pyspark, pytest; print('Environment ready')"
```

The required Java version and Spark configuration should be pinned and
documented once the project selects its target Spark release.

### Run tests

Tests should use small synthetic FASTQ fixtures rather than depending on
large external sequencing datasets.

``` bash
pytest -v
```

Tests should cover:

-   Valid four-line FASTQ records.
-   Multiple records in one file.
-   Empty FASTQ files.
-   Incomplete records.
-   Invalid headers and separators.
-   Invalid nucleotide characters.
-   Invalid quality characters.
-   Sequence/quality length mismatches.
-   Supported compressed and uncompressed inputs.
-   Filename metadata parsing.
-   Multiple input files and UUID association.
-   Correct file-level aggregation and record counts.

------------------------------------------------------------------------

## AWS deployment direction

The intended cloud workflow is:

``` text
                    Data Upload
                         |
                         v
                    Amazon S3
                         |
                         v
                    AWS Airflow
                         |
             +-----------+-----------+
             |                       |
             v                       v
       Archive Extraction      Other prerequisites
             |
             v
       FASTQ Ingestion Task
             |
             v
       Spark Application
             |
             v
       Final Ingestion Outputs
             |
             v
       Downstream NGS Workflow
```

The exact AWS Spark execution service and deployment mechanism will be
finalised during the cloud implementation.

### Security considerations

The platform is intended for sensitive molecular and clinical data.
Cloud implementation must apply least-privilege access, encryption,
controlled access to source data and auditability.

The planned access model distinguishes roles such as:

-   **Uploader / laboratory user:** Can submit permitted input files and
    associated metadata.
-   **Data engineer:** Can operate pipelines and access the minimum data
    required for engineering, without unrestricted access to protected
    patient identifiers.
-   **Administrator:** Has authorised administrative access.

Fine-grained access controls, including column- and row-level
restrictions where applicable, must be enforced by the chosen storage
and processing services. These controls are design goals and should not
be considered implemented until verified in the deployed environment.

------------------------------------------------------------------------

## Engineering principles

1.  **Keep the Spark application modular.** Separate Python modules by
    responsibility, while invoking the complete ingestion workflow from
    one Airflow task.
2.  **Keep DataFrames within the application.** Do not use Airflow XCom
    to transfer DataFrames or create intermediate object-storage files
    solely to connect individual transformation steps.
3.  **Separate file and record data.** Store file metadata once per file
    and associate records using a stable `ingestion_id`.
4.  **Process large inputs carefully.** Do not collect entire FASTQ
    files or all records on the Spark driver.
5.  **Respect FASTQ record boundaries.** Never assume arbitrary text
    partitions align with record boundaries.
6.  **Test with pytest.** Include unit tests for parsing, validation,
    metadata extraction and aggregation.
7.  **Benchmark before optimising.** Compare sequential reference
    processing and Spark execution using the same datasets and
    correctness checks.
8.  **Make ingestion reproducible.** Capture input identifiers, file
    properties, processing status, validation status and relevant
    software configuration.
9.  **Keep sensitive data protected.** Apply least-privilege access and
    avoid exposing protected identifiers in engineering outputs and
    logs.

------------------------------------------------------------------------

## Current development status

The project is being developed incrementally.

  -----------------------------------------------------------------------
  Area                                Status
  ----------------------------------- -----------------------------------
  Repository and local development    In progress / established
  environment                         

  FASTQ sample datasets for local     Available
  testing                             

  Biopython-based FASTQ reader        Implemented as initial reference

  FASTQ validation and metadata       Initial implementation and tests
  extraction                          developed

  Ingestion result model and          Initial implementation and tests
  orchestration                       developed

  PySpark ingestion architecture      Designed

  PySpark record-aware reader         To implement

  PySpark validation and file         To implement
  metadata DataFrames                 

  Spark ingestion aggregation         To implement

  Performance comparison and          Planned
  benchmarking                        

  AWS deployment and Airflow          Planned
  integration                         

  Downstream NGS analysis modules     Planned
  -----------------------------------------------------------------------

Update this table as implementation and testing progress. Do not mark a
component complete until its tests and expected behaviour have been
verified.

------------------------------------------------------------------------

## Roadmap

1.  Complete the local PySpark session and configuration.
2.  Implement record-aware four-line FASTQ ingestion.
3.  Build the file-level metadata DataFrame and stable UUID association.
4.  Implement distributed record validation.
5.  Aggregate validation outcomes and generate ingestion results.
6.  Add pytest coverage for Spark transformations and edge cases.
7.  Benchmark Spark against the existing Biopython reference
    implementation.
8.  Integrate the Spark application with Airflow.
9.  Deploy the ingestion workflow to AWS.
10. Extend the platform with the planned NGS analysis modules.

------------------------------------------------------------------------

## Repository conventions

-   Keep source code, tests, infrastructure and documentation separate.
-   Do not commit large sequencing datasets, clinical data, credentials
    or generated outputs.
-   Use synthetic test data for unit tests.
-   Use feature branches for development and merge completed work
    through the repository's agreed branch and release process.
-   Keep configuration environment-specific and out of source control
    when it contains secrets.

------------------------------------------------------------------------

**MARK-001-HELIX --- Build. Sequence. Analyze.**