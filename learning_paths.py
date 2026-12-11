"""Initial expandable career-path curriculum catalogue for SkillTrack.

Curriculum descriptions are authored starter content. Faculty should review and
extend learning resources and assessment banks before high-stakes use.
"""

PATHS = {
'Software Engineering': ['Computer Systems Fundamentals','Programming Fundamentals','Data Structures and Algorithms','Object-Oriented Design','Software Development Lifecycle','Version Control with Git','Requirements Engineering','Software Architecture and Design Patterns','Unit and Integration Testing','Secure Coding','CI/CD Fundamentals','Team Software Project'],
'Frontend Development': ['Web and Internet Fundamentals','HTML5 Semantic Structure','CSS3 Styling','Responsive Web Design','JavaScript Fundamentals','DOM and Browser APIs','Asynchronous JavaScript','TypeScript Fundamentals','React Components and Hooks','Frontend State Management','Accessibility and Web Performance','Frontend Testing and Deployment'],
'Backend Development': ['Programming Fundamentals','Data Structures and Algorithms','HTTP and REST Fundamentals','Python or Java Backend Programming','Backend Framework Fundamentals','SQL and Relational Databases','Data Modelling and ORM','Authentication and Authorization','API Validation and Testing','Caching and Background Jobs','Backend Security','Service Deployment and Monitoring'],
'Full-Stack Development': ['Computer and Internet Fundamentals','Programming Fundamentals','HTML5','CSS3 and Responsive Design','JavaScript Fundamentals','Git and GitHub','Advanced JavaScript and TypeScript','React Fundamentals','Frontend State Management','Backend Programming','HTTP and REST API Design','Backend Framework','SQL and Database Design','Authentication and Authorization','API and Integration Testing','Web Application Security','Docker and CI/CD','Full-Stack Capstone Project'],
'Mobile App Development': ['Programming Fundamentals','Mobile Platform Fundamentals','UI and UX Principles','Kotlin or Swift Fundamentals','Mobile Layouts and Navigation','Networking and REST APIs','Local Storage and Persistence','App Architecture and State','Authentication and Permissions','Mobile Testing','Performance and Accessibility','Build and Store Release'],
'Desktop Application Development': ['Programming Fundamentals','Object-Oriented Programming','Desktop UI Framework','Event-Driven Programming','File and Data Persistence','Database Integration','Concurrency Fundamentals','Application Packaging','Desktop Testing','Security and Updates','Cross-Platform Design','Desktop Capstone'],
'Game Development': ['Programming Fundamentals','Mathematics for Games','Game Loop and Input','2D Graphics Fundamentals','3D Graphics Fundamentals','Physics and Collision','Game Engine Fundamentals','Game AI and Behaviour','Audio and Animation','Game UI and UX','Profiling and Optimization','Game Publishing Project'],
'Embedded Systems Development': ['C Programming','Digital Logic Fundamentals','Computer Architecture','Microcontroller Fundamentals','GPIO and Peripheral Interfaces','Interrupts and Timers','Serial Communication Protocols','Real-Time Operating Systems','Embedded Debugging','Power and Memory Optimization','Embedded Security','Firmware Capstone'],
'Data Analytics': ['Spreadsheet and Data Literacy','Python Fundamentals','SQL Fundamentals','Data Cleaning','Exploratory Data Analysis','Statistics for Analytics','Data Visualization','Dashboard Design','Business Metrics and KPIs','Analytical Storytelling','Experiment and A/B Analysis','Analytics Portfolio Project'],
'Data Science': ['Python Programming','Mathematics for Data Science','Probability and Statistics','NumPy','Pandas','Data Cleaning and EDA','Data Visualization','Feature Engineering','Supervised Learning','Unsupervised Learning','Model Evaluation','Experiment Tracking and Portfolio Project'],
'Data Engineering': ['Computer and Programming Fundamentals','Python Programming','Advanced Python','SQL','Database Management Systems','Linux and Command Line','Git and GitHub','Data Formats and Serialization','Data Cleaning and Transformation','ETL and ELT Pipelines','Data Warehousing','Dimensional Modelling','Apache Spark','Distributed Data Processing','Workflow Orchestration','Cloud Fundamentals','Cloud Data Services','Pipeline Monitoring and Governance','End-to-End Data Pipeline Project'],
'Business Intelligence': ['Business Data Fundamentals','SQL for Reporting','Data Warehousing Concepts','Dimensional Modelling','ETL Fundamentals','Data Quality','BI Tool Fundamentals','Dashboard and Report Design','DAX or Calculated Metrics','KPI Design','Self-Service BI Governance','Business Intelligence Project'],
'Database Administration': ['Database Fundamentals','Relational Data Modelling','Advanced SQL','Transactions and ACID','Indexing and Query Optimization','Backup and Recovery','Database Security','User and Role Administration','Replication and High Availability','Performance Monitoring','Database Automation','Administration Capstone'],
'Big Data Engineering': ['Python and Java Fundamentals','Linux and Distributed Systems','SQL and NoSQL Databases','Distributed Storage Concepts','Hadoop Ecosystem','Apache Spark','Streaming Data Fundamentals','Kafka Fundamentals','Data Lake Architecture','Cluster Resource Management','Big Data Security','Scalable Data Pipeline Project'],
'Artificial Intelligence': ['Python Programming','Linear Algebra for AI','Probability and Statistics','Search and Problem Solving','Knowledge Representation','Reasoning and Logic','Machine Learning Fundamentals','Neural Network Fundamentals','Natural Language Processing Overview','Computer Vision Overview','Responsible AI and Evaluation','Applied AI Project'],
'Machine Learning Engineering': ['Python Programming','Mathematics for Machine Learning','Probability and Statistics','NumPy and Pandas','Data Visualization and EDA','Data Preprocessing','Scikit-learn Workflow','Supervised Learning','Unsupervised Learning','Model Evaluation and Validation','Feature Engineering','Hyperparameter Optimization','Neural Networks','Model Deployment','MLOps and Monitoring','End-to-End ML Project'],
'Deep Learning': ['Python Programming','Linear Algebra and Calculus','Probability and Optimization','NumPy and Tensor Operations','Neural Network Fundamentals','Backpropagation and Optimization','PyTorch or TensorFlow','Convolutional Neural Networks','Sequence Models and Attention','Transfer Learning','Model Regularization and Evaluation','Deep Learning Project'],
'Natural Language Processing': ['Python Programming','Linguistics and Text Fundamentals','Text Cleaning and Normalization','Regex and Tokenization','Vector Space Models','TF-IDF and Text Classification','Word Embeddings','Sequence Models','Attention and Transformers','Hugging Face Tooling','NLP Evaluation and Bias','NLP Application Project'],
'Computer Vision': ['Python Programming','Linear Algebra and Image Fundamentals','OpenCV Fundamentals','Image Filtering and Enhancement','Feature Extraction','CNN Fundamentals','Image Classification','Object Detection','Image Segmentation','Transfer Learning','Vision Model Evaluation','Computer Vision Project'],
'Generative AI and LLM Engineering': ['Python Programming','Probability and Linear Algebra Essentials','Neural Network Fundamentals','Transformer Architecture','Large Language Model Concepts','Prompt Design and Evaluation','Embeddings and Semantic Search','Vector Databases','Retrieval-Augmented Generation','Tool Use and Agent Workflows','LLM Safety and Guardrails','LLM Application Project'],
'Cloud Engineering': ['Linux and Networking Fundamentals','Virtualization Concepts','Cloud Computing Fundamentals','Identity and Access Management','Compute Services','Cloud Storage and Databases','Virtual Networks','Infrastructure as Code','Containers and Orchestration','Cloud Security','Reliability and Cost Management','Cloud Deployment Project'],
'DevOps Engineering': ['Linux Administration','Networking Fundamentals','Git and Collaboration','Shell Scripting','CI/CD Principles','Build and Artifact Management','Docker Containers','Kubernetes Fundamentals','Infrastructure as Code','Configuration Management','Monitoring and Logging','DevOps Pipeline Project'],
'Site Reliability Engineering': ['Linux and Networking','Programming and Automation','Distributed Systems Fundamentals','Service Level Indicators and Objectives','Monitoring and Observability','Incident Response','Capacity and Performance','Reliability Engineering','Deployment Safety','Chaos and Resilience Testing','Postmortems and Operations','SRE Capstone'],
'Platform Engineering': ['Linux and Networking','Cloud Fundamentals','Git and CI/CD','Containerization','Kubernetes Fundamentals','Infrastructure as Code','Developer Portals and Golden Paths','Platform APIs and Automation','Secrets and Policy Management','Observability','Platform Reliability','Internal Developer Platform Project'],
'Network Engineering': ['Networking Fundamentals','OSI and TCP/IP Models','IPv4 and IPv6 Addressing','Subnetting','Switching and VLANs','Routing Fundamentals','Wireless Networking','Network Services and DNS','Network Security','Network Monitoring and Troubleshooting','Automation with Python','Network Design Project'],
'Systems Administration': ['Computer Hardware and OS Fundamentals','Linux Command Line','Windows Administration','User and Permission Management','Shell Scripting','Networking and DNS','Storage and Backup','System Services','Patch and Configuration Management','Monitoring and Troubleshooting','System Hardening','Administration Capstone'],
'Cybersecurity Engineering': ['Computer and Network Fundamentals','Linux and Windows Security','Security Principles and Threat Modelling','Cryptography Fundamentals','Identity and Access Management','Secure Software Development','Network Defence','Endpoint Security','Vulnerability Management','Security Monitoring','Incident Response','Security Engineering Project'],
'Ethical Hacking and Penetration Testing': ['Networking Fundamentals','Linux Fundamentals','Web Technology Fundamentals','Security Concepts and Ethics','Reconnaissance in Authorized Labs','Scanning and Enumeration','Web Application Security','Common Vulnerability Classes','Exploit Validation in Legal Labs','Reporting and Remediation','Retesting and Risk Rating','Controlled Penetration Testing Project'],
'Security Operations and Incident Response': ['Networking and Operating System Fundamentals','Security Monitoring Concepts','Log Collection and Analysis','SIEM Fundamentals','Endpoint Detection Concepts','Threat Intelligence','Alert Triage','Incident Handling Lifecycle','Digital Evidence Preservation','Detection Rule Development','Threat Hunting in Lab Data','SOC Simulation Project'],
'Digital Forensics': ['Operating System Fundamentals','Storage and File Systems','Forensic Principles and Legal Ethics','Evidence Handling and Chain of Custody','Disk Imaging Concepts','File System Examination','Operating System Artefacts','Network Forensics Fundamentals','Timeline Analysis','Memory Forensics Concepts','Forensic Reporting','Forensics Lab Project'],
'Software Testing and QA Automation': ['Software Testing Fundamentals','Test Planning and Design','Equivalence Partitioning and Boundary Values','Unit Testing','API Testing','Web UI Automation','Test Framework Design','Continuous Testing and CI','Performance Testing Fundamentals','Security Testing Fundamentals','Defect Management and Metrics','Test Automation Project'],
'Blockchain and Distributed Application Development': ['Programming Fundamentals','Cryptography Fundamentals','Distributed Systems','Blockchain Architecture','Consensus Mechanisms','Smart Contract Programming','Smart Contract Testing','Decentralized Application Architecture','Wallets and Web3 Integration','Blockchain Security','Scaling and Interoperability','DApp Capstone Project'],
}

RESOURCE_HINTS = {
 'Python':'Python official tutorial: https://docs.python.org/3/tutorial/',
 'SQL':'SQLBolt interactive lessons: https://sqlbolt.com/',
 'Web':'MDN Web Docs: https://developer.mozilla.org/',
 'Git':'Pro Git book: https://git-scm.com/book/en/v2',
 'Linux':'The Linux command line: https://linuxcommand.org/',
 'Machine Learning':'scikit-learn user guide: https://scikit-learn.org/stable/user_guide.html',
 'Deep Learning':'PyTorch tutorials: https://pytorch.org/tutorials/',
 'Cloud':'AWS Skill Builder: https://skillbuilder.aws/',
 'Security':'OWASP Web Security Testing Guide: https://owasp.org/www-project-web-security-testing-guide/',
 'Data':'Kaggle Learn: https://www.kaggle.com/learn',
 'Network':'Cisco Networking Academy: https://www.netacad.com/',
 'Default':'Official documentation and a guided hands-on lab selected by faculty.'
}

def resource_for(skill):
    for key, value in RESOURCE_HINTS.items():
        if key.lower() in skill.lower(): return value
    if any(x in skill.lower() for x in ('data','analytics','statistics','visualization')): return RESOURCE_HINTS['Data']
    if any(x in skill.lower() for x in ('security','forensic','hacking','incident')): return RESOURCE_HINTS['Security']
    if any(x in skill.lower() for x in ('network','routing','switching')): return RESOURCE_HINTS['Network']
    return RESOURCE_HINTS['Default']

def question_bank_for(skill):
    """Return a topic-matched starter bank. Faculty should validate every item before formal use."""
    s = skill.lower()
    banks = [
      (('python','programming fundamentals','scripting'), [
        ('Which Python type is immutable?', ['list','dictionary','tuple','set'], 2, 'A tuple cannot be modified after creation.'),
        ('What does a function return when no return statement is executed?', ['0','None','False','An empty list'], 1, 'Python functions return None by default.'),
        ('Which construct handles an exception?', ['if/else','for','try/except','with'], 2, 'try/except handles runtime exceptions.'),
        ('What is the average-case lookup complexity of a dictionary key?', ['O(1)','O(n)','O(log n)','O(n²)'], 0, 'Hash-table lookup is expected O(1) on average.'),
        ('Which expression creates a list comprehension?', ['{x for x in xs}','(x for x in xs)','[x*x for x in xs]','dict(x for x in xs)'], 2, 'Square brackets with an expression and iteration form a list comprehension.')]),
      (('sql','database','data modelling','warehouse','relational'), [
        ('Which SQL clause filters groups after aggregation?', ['WHERE','HAVING','ORDER BY','LIMIT'], 1, 'HAVING filters grouped rows after aggregate evaluation.'),
        ('What does a primary key guarantee?', ['Rows are uniquely identifiable','Values may be duplicated','Every column is indexed','The table is sorted'], 0, 'A primary key uniquely identifies each row and cannot be NULL.'),
        ('Which join returns only matching rows from both tables?', ['LEFT JOIN','FULL OUTER JOIN','INNER JOIN','CROSS JOIN'], 2, 'INNER JOIN returns rows satisfying the join condition.'),
        ('What is the main purpose of normalization?', ['Increase duplicate data','Reduce update anomalies','Remove all foreign keys','Encrypt columns'], 1, 'Normalization structures relations to reduce redundancy and anomalies.'),
        ('Which ACID property ensures committed data survives a crash?', ['Atomicity','Consistency','Isolation','Durability'], 3, 'Durability preserves committed transactions.')]),
      (('machine learning','deep learning','neural network','artificial intelligence','computer vision','natural language','generative ai','llm'), [
        ('Why is a separate test set retained until final evaluation?', ['To tune every epoch','To estimate generalization on unseen data','To increase training size','To remove labels'], 1, 'The test set provides an unbiased final estimate when not used for tuning.'),
        ('A large training score and much lower validation score most strongly suggests:', ['Underfitting','Overfitting','Perfect calibration','Data normalization'], 1, 'The model may have memorized training patterns.'),
        ('What is data leakage?', ['Using only numeric data','Information unavailable at prediction time entering model development','Shuffling training rows','Using a validation set'], 1, 'Leakage makes evaluation overly optimistic by exposing target-related information.'),
        ('Which metric is usually more informative than accuracy for a highly imbalanced binary task?', ['Only accuracy','Precision/recall or PR-AUC','Training loss alone','Number of epochs'], 1, 'Precision-recall measures expose minority-class performance.'),
        ('What does regularization primarily aim to do?', ['Increase model complexity without limit','Discourage overly complex fits','Replace validation','Guarantee zero error'], 1, 'Regularization penalizes complexity to improve generalization.')]),
      (('network','routing','switching','tcp/ip','wireless','dns'), [
        ('Which protocol provides reliable, ordered byte-stream delivery?', ['UDP','IP','TCP','ARP'], 2, 'TCP provides connection-oriented reliable ordered delivery.'),
        ('What is the primary role of DNS?', ['Encrypt web traffic','Map domain names to resource records such as IP addresses','Assign MAC addresses','Route packets between autonomous systems'], 1, 'DNS resolves names to records including address records.'),
        ('A /24 IPv4 prefix contains how many total addresses?', ['64','128','256','512'], 2, 'There are 2^(32−24) = 256 total addresses.'),
        ('Which device primarily forwards frames using MAC addresses?', ['Router','Layer-2 switch','Application proxy','Repeater'], 1, 'Layer-2 switches use MAC address tables.'),
        ('Which OSI layer is responsible for end-to-end transport services?', ['Network','Data Link','Transport','Physical'], 2, 'The transport layer provides end-to-end transport services.')]),
      (('web','frontend','html','css','javascript','react','backend','http','api'), [
        ('Which HTTP method is conventionally used to retrieve a representation?', ['POST','GET','PATCH','DELETE'], 1, 'GET requests a representation of a resource.'),
        ('Which response status indicates successful resource creation?', ['200','201','301','404'], 1, '201 Created indicates that a resource was created.'),
        ('What is the purpose of semantic HTML elements?', ['Only visual styling','Communicate document structure and meaning','Replace CSS','Execute server code'], 1, 'Semantic elements convey structure to browsers and assistive technology.'),
        ('Which practice reduces cross-site scripting risk when rendering untrusted text?', ['Disable TLS','Context-aware output encoding','Store passwords in plain text','Trust client-side validation'], 1, 'Context-aware encoding prevents input from becoming executable markup/script.'),
        ('What is a key benefit of component-based UI architecture?', ['Eliminates testing','Encapsulates reusable interface and behaviour','Removes state','Guarantees accessibility'], 1, 'Components encapsulate reusable UI units.')]),
      (('cloud','devops','sre','platform','container','kubernetes','virtualization'), [
        ('What is the principle of least privilege?', ['Give every user admin access','Grant only permissions needed for a task','Share one root account','Disable audit logs'], 1, 'Least privilege limits access to the minimum required.'),
        ('What is the main purpose of autoscaling?', ['Encrypt disks','Adjust capacity in response to demand','Replace backups','Remove monitoring'], 1, 'Autoscaling changes capacity based on configured demand signals.'),
        ('Which property distinguishes a container from a full virtual machine?', ['Containers share the host kernel','Containers always include a separate kernel','Containers cannot be isolated','VMs have no operating system'], 0, 'Containers isolate processes while sharing the host kernel.'),
        ('What does a CI pipeline typically automate?', ['Only user registration','Build and test steps on code changes','Physical server repair','Manual approvals only'], 1, 'Continuous integration automates repeatable build and test checks.'),
        ('An SLO is best described as:', ['A source-code license','A target level for a service indicator','A database index','A deployment artifact'], 1, 'A service level objective defines a target for an SLI.')]),
      (('security','cyber','forensic','hacking','incident','cryptography','ethical'), [
        ('Which security property protects information from unauthorized disclosure?', ['Availability','Confidentiality','Non-repudiation','Maintainability'], 1, 'Confidentiality restricts information disclosure.'),
        ('Why should passwords be stored using a salted password-hashing function?', ['To make recovery easy','To resist offline guessing and rainbow-table reuse','To allow plaintext search','To avoid authentication'], 1, 'Salted, slow password hashing raises the cost of offline attacks.'),
        ('What is the first priority during incident response?', ['Delete all logs','Follow the response plan and establish scope while preserving evidence','Publicly disclose credentials','Reimage every system immediately'], 1, 'A controlled response preserves evidence and supports accurate scoping.'),
        ('Which control most directly mitigates SQL injection?', ['String concatenation','Parameterized queries','Longer usernames','Client-side hiding'], 1, 'Parameterized queries separate data from executable SQL.'),
        ('What does chain of custody document?', ['UI colour choices','Evidence handling and transfers over time','Network bandwidth','Password complexity'], 1, 'Chain of custody records who handled evidence and when.')]),
      (('testing','quality assurance','qa','test automation'), [
        ('Boundary-value analysis focuses on:', ['Random values only','Values at and around input boundaries','Only source-code comments','Database backups'], 1, 'Defects often occur at range boundaries.'),
        ('What is regression testing intended to detect?', ['New feature requests','Previously working behaviour broken by a change','Only performance bottlenecks','Missing documentation'], 1, 'Regression tests check that changes did not break existing behaviour.'),
        ('A mock object is primarily used to:', ['Replace the production database permanently','Control or observe a dependency during a test','Encrypt test output','Measure network latency'], 1, 'Mocks isolate a unit by simulating dependencies.'),
        ('Which test level typically checks interactions among integrated components?', ['Unit','Integration','Static analysis only','Acceptance only'], 1, 'Integration testing evaluates component interactions.'),
        ('What is the purpose of test coverage?', ['Prove absence of defects','Measure which code or requirements were exercised','Replace assertions','Guarantee performance'], 1, 'Coverage indicates exercised code or requirements, not correctness.')]),
      (('algorithm','data structure','complexity','graph','search','sorting'), [
        ('What is the time complexity of binary search on a sorted array?', ['O(n)','O(log n)','O(n log n)','O(1) always'], 1, 'Binary search halves the remaining search interval.'),
        ('Which data structure follows LIFO ordering?', ['Queue','Stack','Heap','Graph'], 1, 'A stack removes the most recently added item first.'),
        ('What does Big-O notation describe?', ['Exact runtime in seconds','Asymptotic growth of resource use','Compiler version','Memory address'], 1, 'Big-O expresses an upper-bound growth rate.'),
        ('Which traversal uses a queue in its standard implementation?', ['Depth-first search','Breadth-first search','Binary search','Insertion sort'], 1, 'BFS uses a queue to explore nodes level by level.'),
        ('Which sorting algorithm has guaranteed O(n log n) worst-case time?', ['Quick sort in all cases','Merge sort','Bubble sort','Selection sort'], 1, 'Merge sort has O(n log n) worst-case time.')]),
      (('git','version control','collaboration'), [
        ('What does a Git commit represent?', ['A remote server','A recorded snapshot in repository history','A network protocol','A deleted branch'], 1, 'A commit records a snapshot and metadata in the history.'),
        ('What is a branch commonly used for?', ['Encrypting files','Isolating parallel development work','Replacing tests','Compressing commits'], 1, 'Branches support parallel changes before integration.'),
        ('What does a merge conflict indicate?', ['Git is corrupted','Changes overlap and require human resolution','A commit is unsigned','The repository is private'], 1, 'Conflicting edits cannot be automatically reconciled.'),
        ('Which command stages changes for the next commit?', ['git push','git add','git fetch','git log'], 1, 'git add places changes in the index.'),
        ('Why use a pull request/code review?', ['To avoid version history','To inspect and discuss changes before integration','To disable CI','To store secrets'], 1, 'Review supports quality, traceability and shared understanding.')]),
    ]
    for keys, bank in banks:
        if any(k in s for k in keys):
            return [{'question':q,'options':opts,'answer':ans,'explanation':exp} for q,opts,ans,exp in bank]
    # A domain-neutral assessment is reserved for competencies with no mapped topic family.
    return [
      {'question':f'Which outcome best demonstrates mastery of {skill}?','options':['A reproducible artefact validated against stated requirements','A copied definition without application','An untested claim','Attendance without evidence'],'answer':0,'explanation':'Competence should be demonstrated through verifiable performance evidence.'},
      {'question':f'When evaluating a solution in {skill}, which practice is most defensible?','options':['Ignore assumptions','State assumptions and validate against criteria','Select evidence after seeing the desired result','Avoid documenting limitations'],'answer':1,'explanation':'Explicit assumptions and predefined validation criteria improve validity.'},
      {'question':f'Which evidence is strongest for assessing {skill}?','options':['A dated, reproducible work product with evaluation evidence','A self-rating alone','A copied slide','An attendance record'],'answer':0,'explanation':'Authentic and reproducible artefacts provide stronger evidence.'},
      {'question':f'Why should limitations be documented in a {skill} project?','options':['To hide weaknesses','To make scope and interpretation transparent','To inflate scores','To avoid review'],'answer':1,'explanation':'Transparent limitations support responsible interpretation.'},
      {'question':f'What should happen when an assessment result is below the criterion?','options':['Unlock the next module anyway','Provide targeted feedback and another learning opportunity','Delete the attempt','Change the criterion retrospectively'],'answer':1,'explanation':'Formative feedback should guide remediation and reassessment.'}
    ]

def build_catalogue():
    catalogue=[]
    for path, skills in PATHS.items():
        # Keep each initial roadmap within the agreed 8–10 module range.
        # Preserve the first nine foundational modules and the original capstone.
        skills = skills if len(skills) <= 10 else skills[:9] + [skills[-1]]
        modules=[]
        for idx, skill in enumerate(skills, 1):
            modules.append({
                'order': idx, 'name': skill,
                'objective': f'Explain the core concepts of {skill.lower()}, apply them to a practical scenario, and evaluate the quality of the result.',
                'learning_material': resource_for(skill),
                'practice': f'Complete a guided lab for {skill.lower()}, document the steps, and submit a small demonstrable outcome for review.',
                'mcq_bank': question_bank_for(skill),
                'practical_task': f'Build or analyse a small, testable artefact that applies {skill.lower()}. Include input, expected output, validation steps and a short explanation.'
            })
        catalogue.append({'name':path,'description':f'An ordered learning roadmap covering foundational through applied competencies in {path.lower()}.','modules':modules})
    return catalogue
