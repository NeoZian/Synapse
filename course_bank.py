"""Two curriculum catalogues and deterministic draft MCQ bank.

Each week contains 50 items with a stable id, four (or for inherited 2026 items,
three) choices, one correct answer, rationale, difficulty, and a concept tag.
These are generated *draft* assessments, not independently validated instruments.
"""
from __future__ import annotations
import hashlib
import random
from curriculum import MODULES as PY_MODULES

# For every course/week: 10 concepts, each with accurate definition and classroom scenario.
# Parallel-form variants intentionally test the same central concept with different
# applied prompts; deduplicating strings is NOT proof of psychometric independence.
PY_CONCEPTS = {
1: [
('Decomposition','breaking a large problem into smaller manageable tasks','splitting an invoice workflow into input, calculation, and output steps'),
('Algorithm','a finite sequence of unambiguous instructions for a task','writing steps to calculate total sales before coding'),
('Pseudocode','language-independent description of algorithm steps','writing IF customer is eligible THEN apply a discount'),
('IPO model','categorising a solution as inputs, processes, and outputs','identifying quantity, multiplication, and receipt as three stages'),
('Variable','a name that refers to a value used in a program','storing quantity under the name units'),
('Comment','text for human readers that Python does not execute','placing a hash-prefixed explanation above a calculation'),
('Syntax error','invalid code grammar that prevents normal parsing','forgetting a closing parenthesis in print()'),
('Logic error','valid code that produces an incorrect result','using addition instead of multiplication for item cost'),
('Trace table','a tabular record of variable values across execution steps','recording the running total after each instruction'),
('Test case','an input together with the expected behaviour or result','checking an invoice at zero quantity and at a normal quantity')],
2: [
('int','the Python type representing integers','storing a whole-number stock count'),
('float','the built-in type for approximate floating-point numbers','storing a measured temperature with decimals'),
('str','the Python type representing text','storing a customer reference including leading zeroes'),
('bool','the Python type with True and False values','storing whether an order was paid'),
('type conversion','explicitly changing a value between compatible types','converting input text 12 into the integer 12'),
('modulo operator','operator % returning remainder after division','checking whether an order identifier is even'),
('exponentiation','operator ** raising a base to a power','computing a value squared using ** 2'),
('equality comparison','operator == testing whether two expressions match','comparing a submitted PIN with an expected PIN'),
('f-string','formatted string literal interpolating expressions','printing an invoice total to two decimal places'),
('Decimal','decimal arithmetic type often preferred for exact monetary decimals','avoiding binary floating-point rounding in currency calculations')],
3: [
('if statement','conditional block executed when its condition is true','checking whether a grade meets the pass mark'),
('elif branch','another mutually exclusive conditional option after if','selecting merit only if distinction did not apply'),
('else branch','default conditional block when earlier branches fail','showing an invalid category if no options match'),
('and operator','Boolean conjunction requiring both conditions','checking age eligibility and membership status'),
('or operator','Boolean disjunction requiring at least one condition','accepting a student or employee concession'),
('not operator','Boolean negation','checking that an account is not locked'),
('comparison chaining','testing adjacent relations in one expression','validating a mark using 0 <= mark <= 100'),
('boundary-value test','a test at or immediately around a threshold','testing 49, 50, and 51 against a pass threshold'),
('nested conditional','a decision statement inside another decision block','checking a shipping option inside a selected country'),
('input validation','verifying that incoming data satisfies defined constraints','rejecting a negative price before applying a discount')],
4: [
('for loop','iteration over elements from an iterable','processing each item in a list of invoices'),
('while loop','iteration controlled by a Boolean condition','repeating a prompt until a valid PIN arrives'),
('range','sequence-like iterable of integers over a specified interval','producing indexes 0 to 4 using range(5)'),
('accumulator','variable collecting a running aggregate','adding each order amount to a total'),
('counter','variable recording the number of occurrences','counting students whose marks exceed 50'),
('break','statement immediately ending the nearest enclosing loop','stopping a search after finding the matching record'),
('continue','statement moving directly to the next loop iteration','skipping invalid entries while processing transactions'),
('enumerate','iterable yielding index-and-value pairs','printing each item with its position'),
('nested loop','loop inside another loop','printing a multiplication table by row and column'),
('infinite loop','loop that does not reach a terminating condition','forgetting to update a countdown in a while loop')],
5: [
('list','ordered mutable collection allowing duplicate values','appending daily sales figures to a series'),
('tuple','ordered immutable collection','storing fixed latitude and longitude as a pair'),
('set','unordered collection with unique members','removing duplicate course tags'),
('dictionary','mapping from unique keys to corresponding values','looking up student marks by student ID'),
('slice','operation retrieving a range of sequence positions','selecting the first five entries from a list'),
('list comprehension','compact expression building a list from an iterable','calculating discounted prices using a single expression'),
('membership test','operation testing whether an element belongs to a collection','checking if an item code is in an allowed set'),
('dictionary get','mapping lookup with a configurable fallback','looking up a missing key without raising KeyError'),
('mutable collection','collection whose contents can be changed after creation','updating a list in place'),
('iteration over items','visiting key-value pairs in a mapping','printing names and scores using dict.items()')],
6: [
('function','named reusable block of code called to perform a task','creating a reusable calculate_tax routine'),
('parameter','named input declared in a function signature','declaring price in def tax(price):'),
('argument','value supplied when calling a function','passing 25 to calculate_tax(25)'),
('return statement','statement that sends a result back to the caller','returning total instead of just printing it'),
('local variable','name bound within a function scope','storing a temporary subtotal inside calculate_bill'),
('default parameter','parameter with a fallback value used when omitted','setting vat_rate=0.2 in a definition'),
('docstring','string documenting a callable or module','placing triple-quoted function guidance after def'),
('recursion','function implementation that calls itself','computing factorial using a base case'),
('pure function','function without observable side effects for identical inputs','calculating net salary without modifying global state'),
('unit test','automated test checking a small unit of behaviour','asserting a tax function returns the expected amount')],
7: [
('module','Python file or namespace containing reusable definitions','importing a self-written calculations.py file'),
('package','organised collection of related Python modules','grouping several utilities into one importable directory'),
('import','statement making module contents available','using import math before calling math.sqrt'),
('math module','standard library tools for mathematical operations','using sqrt to calculate a square root'),
('datetime module','standard library objects for dates and times','recording the current date of an order'),
('random module','pseudo-random value generators','selecting a test sample using a controlled seed'),
('pathlib','object-oriented interfaces for file paths','constructing an output path portably'),
('json module','standard library support for JSON serialization','encoding a configuration dictionary as JSON'),
('pip','common command-line package installer','installing a third-party library in a virtual environment'),
('virtual environment','isolated Python package installation context','keeping one project’s dependencies separate from another')],
8: [
('try block','section containing operations whose exceptions are caught','attempting to convert user text to a number'),
('except block','handler for a specified exception','displaying a clear message after ValueError'),
('else clause','exception construct executed when no exception occurred','saving data only after a parse succeeded'),
('finally clause','cleanup section run whether or not an exception occurs','releasing a file resource after processing'),
('ValueError','exception for valid type but invalid supplied value','calling int on a nonnumeric string'),
('ZeroDivisionError','exception raised by division by zero','dividing a value by a zero denominator'),
('TypeError','exception for an operation applied to an incompatible type','adding an integer to a string without conversion'),
('raise statement','statement deliberately signalling an exception','rejecting a negative quantity with raise ValueError'),
('validation','checking inputs against constraints before processing','verifying that a percentage lies within 0 and 100'),
('specific exception handler','handler targeted at known error types','catching FileNotFoundError rather than every exception')],
9: [
('read mode','file access mode for existing content without writing','opening a report with mode r'),
('write mode','file mode creating or replacing content','overwriting an exported report with mode w'),
('append mode','file mode adding content to the end','adding an activity entry to a log file'),
('with statement','context manager syntax for reliable resource cleanup','opening a file with with open(...) as f'),
('encoding','mapping between characters and byte representations','using UTF-8 for multilingual text'),
('CSV','delimited text format for tabular rows','exporting learner scores for spreadsheet analysis'),
('JSON','structured data format using objects and arrays','saving configuration settings as nested objects'),
('csv.DictReader','CSV utility yielding row dictionaries','reading a marks file using column headers'),
('json.load','function decoding a JSON document from a file','restoring saved application settings'),
('FileNotFoundError','exception when a requested file path does not exist','handling a missing report file')],
10: [
('class','blueprint defining object attributes and methods','declaring a StudentRecord type'),
('instance','individual object created from a class','creating an object representing a particular student'),
('__init__','special initialisation method of an instance','assigning attributes when a new Customer is created'),
('self','conventional name for current instance reference','reading self.balance inside a method'),
('attribute','named state stored on an object','storing account.balance'),
('method','function associated with a class','adding a deposit method to BankAccount'),
('encapsulation','organising state and operations behind a clear interface','controlling balance changes through account methods'),
('inheritance','creating a specialised class from a base class','making StaffUser inherit common User properties'),
('polymorphism','sharing an interface across different concrete types','calling render on several document classes'),
('composition','building an object using contained component objects','giving Order a Customer and a set of LineItem objects')],
11: [
('SQLite','embedded relational database stored in a local file','saving persistent student records without a server'),
('DDL','SQL statements for defining database structure','executing CREATE TABLE for a new entity'),
('INSERT','SQL command adding new records','saving a newly registered user'),
('SELECT','SQL query retrieving records','listing students with marks above 60'),
('UPDATE','SQL command modifying stored values','changing a customer telephone number'),
('DELETE','SQL command removing matching records','deleting an obsolete test row'),
('primary key','column or columns uniquely identifying a row','ensuring each student has a unique ID'),
('foreign key','constraint relating one table to another','linking an enrolment to a course ID'),
('parameterised SQL','SQL execution with data bound separately from the query','using a question-mark placeholder for a user ID'),
('transaction','all-or-nothing group of database operations','ensuring two linked ledger updates either both succeed or roll back')],
12: [
('requirements specification','written description of desired system behaviours','recording what a shop needs from inventory software'),
('CRUD workflow','create, read, update, and delete operations','adding and maintaining inventory items'),
('acceptance criteria','testable conditions determining whether a feature meets expectations','requiring a duplicate ID to produce a useful error'),
('modular design','splitting software into coherent reusable components','separating data access from the menu interface'),
('test plan','structured list of cases and expected results','documenting tests for valid and invalid payments'),
('error handling','planned response to exceptional or invalid conditions','showing a safe message after database failure'),
('data persistence','retaining information across application restarts','saving customer records to SQLite'),
('version control','tracking code revisions and facilitating collaboration','committing an implementation milestone in Git'),
('user documentation','instructions explaining how a system is operated','writing a start-up and backup guide'),
('integration testing','checking that components operate together','testing that a form saves data then retrieves it correctly')]
}

# Business Information System & Management: a separate 12-week curriculum.
# Introductory course content and all assessment questions are original educator-editable drafts.
BIS_SPEC = [
(1,'Foundations of Business Information Systems','Explain information systems, digital business, and the role of data in organisations',[
('information system','people, processes, data, and technology working together to produce useful information','analysing a sales workflow with employees, policies, databases and software'),
('data','raw observations not yet interpreted in business context','capturing each till transaction as a timestamp and amount'),
('information','organised data made meaningful for a decision','reporting total weekly revenue by store'),
('knowledge','interpreted information used to guide action','using recurring purchasing patterns to plan stock'),
('TPS','transaction processing system recording routine business events','recording every customer purchase and refund'),
('MIS','management information system providing regular operational and managerial reports','generating a monthly departmental performance summary'),
('DSS','decision support system for exploring alternatives and scenarios','comparing cash-flow consequences of three pricing strategies'),
('ERP','integrated enterprise resource planning system joining core departments','linking purchasing, finance and inventory in one system'),
('CRM','customer relationship management system for customer interactions','tracking leads and support tickets'),
('digital transformation','organisation-wide change enabled by digital capabilities','redesigning customer onboarding around self-service and automation')]),
(2,'Information Systems, Organisations and Strategy','Evaluate how information systems contribute to business strategy and competitive advantage',[
('competitive advantage','capability allowing a firm to outperform relevant competitors','using superior fulfilment processes to increase customer retention'),
('Porter five forces','framework analysing industry competition and bargaining conditions','examining buyers, suppliers, entrants, substitutes and rivalry'),
('value chain','linked primary and support activities that create customer value','mapping inbound logistics through sales and after-service'),
('SWOT','framework identifying strengths, weaknesses, opportunities and threats','evaluating internal capability and external market risks'),
('strategic alignment','fit between business goals and information technology priorities','funding customer analytics because retention is a core strategy'),
('digital platform','technology environment connecting users, services or partners','operating a marketplace linking buyers and sellers'),
('network effect','increased value from additional compatible participants','a collaboration platform becoming more useful as teams join'),
('change management','structured support for people adopting new ways of working','training staff before rolling out a new ERP system'),
('stakeholder analysis','identifying affected groups and their needs or influence','consulting end users, owners and regulators during system planning'),
('balanced scorecard','framework combining financial and non-financial strategic measures','tracking customer, process, learning and financial targets')]),
(3,'Business Processes and Process Improvement','Model, measure and improve business processes and automation opportunities',[
('business process','repeatable sequence of related activities delivering an outcome','handling an order from receipt to delivery'),
('BPMN','standard graphical notation for modelling business processes','drawing tasks, gateways and events in a process workflow'),
('process owner','person accountable for an end-to-end business process','assigning responsibility for invoice-to-payment performance'),
('cycle time','elapsed time needed to complete one process instance','measuring time from order received to order dispatched'),
('bottleneck','step limiting throughput of a wider process','finding the approval stage causing a queue'),
('process mapping','visual documentation of current workflow steps','diagramming student enrolment approval stages'),
('RPA','software automation of repetitive rule-based interface tasks','copying standard invoice fields from one system to another'),
('process KPI','quantitative indicator of process performance','tracking the percentage of orders delivered on time'),
('continuous improvement','ongoing small changes informed by performance evidence','running iterative plan-do-check-act cycles'),
('exception flow','process branch for failures or unusual conditions','routing rejected payments to manual review')]),
(4,'Data Management, Databases and Governance','Apply data modelling, data quality, and information-governance concepts',[
('relational database','data store organised as connected tables','storing students, courses and enrolments in separate tables'),
('primary key','field or field combination identifying one table record','using a unique order ID'),
('foreign key','reference enforcing relationships between tables','linking an invoice to an existing customer'),
('normalisation','structuring relational tables to reduce avoidable duplication','separating customer address from repeated order rows'),
('data quality','fitness of data for intended business use','checking completeness, validity and accuracy of addresses'),
('master data','shared core entities used across applications','maintaining one authoritative product catalogue'),
('data dictionary','documentation of data fields, types and meanings','defining what net_revenue means in every report'),
('data steward','role accountable for data definition and operational quality','assigning responsibility for customer data standards'),
('ETL','extract-transform-load pipeline for combining and preparing data','cleaning monthly source files before loading a reporting store'),
('data lineage','record of where data originated and how it was transformed','tracing a KPI from dashboard to raw transactions')]),
(5,'Enterprise Applications: ERP, CRM and SCM','Explain enterprise integration and major organisational application categories',[
('ERP','shared system integrating finance, procurement, inventory and operations','posting a purchase invoice and updating inventory in one workflow'),
('CRM','system managing customer relationships, sales and service','tracking the life cycle of a prospective client'),
('SCM','coordination of suppliers, logistics, inventory and distribution','forecasting materials needed across a supply network'),
('HRIS','information system supporting human resources processes','tracking leave approvals and employee records'),
('API','defined software interface for controlled system-to-system requests','sending an order status update from ERP to a website'),
('integration middleware','software connecting applications and translating messages','synchronising CRM and ERP customer records'),
('data silo','isolated store that prevents consistent information sharing','keeping incompatible duplicate customer files per department'),
('master data management','controls for consistent shared core data','resolving duplicate supplier identifiers across systems'),
('business continuity','capability to restore essential operations after disruption','planning alternative order fulfilment during outages'),
('vendor lock-in','high switching costs from dependence on a supplier','finding a proprietary ERP export format difficult to replace')]),
(6,'Business Intelligence, Analytics and KPIs','Interpret reporting, analytics, and meaningful management performance indicators',[
('business intelligence','processes and tools turning data into decision-supporting reports','combining sales sources into a manager dashboard'),
('KPI','metric explicitly connected to a strategic or operational objective','measuring the proportion of shipments delivered on time'),
('leading indicator','measure providing an early signal about possible outcomes','tracking qualified leads before future sales'),
('lagging indicator','measure recording an outcome already achieved','reporting last quarter revenue'),
('dashboard','visual display of selected business measures','monitoring sales, margin and fulfilment on one screen'),
('data warehouse','consolidated store optimised for analytical queries','integrating several years of transaction data for reporting'),
('descriptive analytics','analysis explaining what has happened','summarising monthly order volume'),
('predictive analytics','analysis forecasting likely future outcomes','estimating next month demand from prior sales'),
('prescriptive analytics','analysis recommending actions given objectives and constraints','optimising replenishment quantities under capacity limits'),
('data visualisation','graphical representation designed to reveal patterns accurately','choosing a line chart for monthly trends')]),
(7,'E-Commerce and Digital Business Models','Assess online commerce, digital platforms and customer journeys',[
('B2B commerce','trade in goods or services between businesses','a wholesaler providing an online ordering portal for retailers'),
('B2C commerce','trade from businesses to individual consumers','a shop selling directly to personal buyers online'),
('customer journey','sequence of interactions from awareness through retention','mapping the checkout and post-purchase stages'),
('conversion rate','share of relevant visitors completing a specified action','measuring the percentage of sessions resulting in orders'),
('payment gateway','service authorising and processing digital payments','accepting card payments securely in an online store'),
('shopping cart','online interface collecting items before checkout','saving selected goods across browsing pages'),
('omnichannel','coordinated customer experience across connected channels','supporting returns in store for goods ordered online'),
('subscription model','recurrent charge for continued access to a service','charging organisations monthly for hosted software'),
('digital marketplace','platform connecting multiple buyers and sellers','running a site hosting independent product suppliers'),
('customer acquisition cost','sales and marketing expense per newly acquired customer','dividing campaign spend by new paying customers')]),
(8,'Systems Development, Agile and Project Management','Compare development approaches, project controls and change delivery',[
('SDLC','structured stages from planning through development, testing and operation','documenting requirements before implementing a payroll system'),
('requirements gathering','eliciting stakeholder needs and acceptance conditions','interviewing administrators about enrolment workflows'),
('waterfall','sequential development model with relatively defined phases','progressing through approved analysis, design and build stages'),
('agile','iterative delivery with frequent feedback and adaptation','delivering tested increments of a student portal'),
('user story','short requirement from a user perspective','writing As a tutor I want to approve quiz items so that assessments remain accurate'),
('product backlog','ordered list of product work items','prioritising feature requests for the next sprint'),
('sprint','time-boxed development iteration','planning a two-week delivery cycle'),
('acceptance testing','checking delivery against agreed business criteria','verifying a report correctly exports student attendance'),
('risk register','maintained list of uncertainties and planned responses','tracking delayed supplier integration as a project risk'),
('stakeholder communication','planned information exchange with affected parties','sending progress updates to sponsors and end users')]),
(9,'Cybersecurity, Privacy and Business Risk','Apply basic security, data protection and resilience management',[
('confidentiality','restricting information access to authorised parties','encrypting student records and managing read permissions'),
('integrity','protecting data against unauthorised or accidental alteration','checking whether payment amounts were tampered with'),
('availability','keeping systems usable when needed','designing failover for an online shop'),
('least privilege','granting only the access needed for a role','allowing tutors to grade only their own courses'),
('multi-factor authentication','login requiring different independent proof factors','using a password together with a trusted authenticator'),
('phishing','deceptive message seeking secrets or unsafe actions','identifying a forged password reset email'),
('risk assessment','estimating likelihood and impact of threats to choose controls','prioritising protection for a payment platform'),
('backup','separate recoverable copy used to restore data','restoring a database after corruption'),
('incident response','coordinated actions to detect, contain and recover from security events','isolating a compromised account and recording evidence'),
('data minimisation','collecting and retaining only information needed for a purpose','avoiding unnecessary birthdates in a course survey')]),
(10,'Cloud, Integration and Emerging Technologies','Evaluate cloud service models and opportunities from new enterprise technologies',[
('IaaS','cloud provisioning of compute, storage and networking infrastructure','renting virtual machines rather than buying servers'),
('PaaS','cloud platform offering managed runtime and development services','deploying an application without managing its operating system'),
('SaaS','complete application delivered to users over a network','subscribing to a hosted CRM service'),
('public cloud','provider-operated resources shared across customers with logical isolation','using hyperscaler infrastructure for an online service'),
('hybrid cloud','combined use of private and public computing environments','keeping sensitive core systems on premises and scaling public web services'),
('API integration','structured data exchange through documented interfaces','requesting shipment updates from a logistics provider'),
('IoT','networked physical devices that collect or exchange data','monitoring warehouse temperature using connected sensors'),
('AI-assisted decision support','machine-learning or rule-based analysis supporting human judgments','flagging unusual sales patterns for analyst review'),
('scalability','ability to handle increased load with appropriate resources','serving more users by adding application instances'),
('disaster recovery','planned restoration after a disruptive systems failure','rebuilding services to a defined recovery point')]),
(11,'IT Governance, Ethics and Compliance','Assess accountability, ethical choices, privacy and governance controls',[
('IT governance','decision rights and accountability for effective technology use','establishing who can approve major system investments'),
('IT policy','formal rule directing acceptable technology behaviour','requiring approved retention periods for student data'),
('audit trail','record of events enabling accountability and reconstruction','logging who changed an assessment result and when'),
('risk appetite','level and type of risk an organisation is prepared to accept','setting tolerances for service outages'),
('privacy by design','embedding privacy protections into system development','minimising profile fields before launch'),
('algorithmic bias','systematic unfair outcomes from model data or design','checking recommendations across comparable learner groups'),
('explainability','providing understandable reasons for important model output','showing which mastery gaps drove a study recommendation'),
('accessibility','designing services for users with diverse abilities','supporting keyboard navigation and readable contrast'),
('data retention','rules determining how long information is kept','automatically deleting expired learning logs'),
('governance committee','group overseeing technology priorities and accountability','reviewing proposed data-sharing arrangements')]),
(12,'Integrated Business IS Management Capstone','Plan an information-system improvement with metrics, controls and business benefits',[
('business case','structured justification describing benefits, cost and risk','proposing an inventory system with savings estimates'),
('requirements traceability','mapping requirements through delivery and testing evidence','linking a purchase-order requirement to its acceptance test'),
('process redesign','changing workflow to deliver better measurable outcomes','removing duplicate approvals from customer onboarding'),
('solution architecture','high-level design of system components and interactions','showing web frontend, services and database connections'),
('implementation roadmap','sequenced plan of deliverables and milestones','staging a CRM deployment over twelve weeks'),
('benefits realisation','measuring whether intended improvements actually occur','checking whether order errors fell after rollout'),
('KPI baseline','measured starting value before an intervention','recording current manual processing time'),
('cost-benefit analysis','comparison of expected costs against quantifiable benefits','evaluating the financial case for new software'),
('UAT','end-user testing against realistic business tasks','asking clerks to approve and reject sample invoices'),
('handover','transition of a solution into supported operation','delivering manuals, training and support ownership')])
]

def _make_q(concepts, ix, variant, course_code, mid):
    term,definition,scenario = concepts[ix]
    distractors=[j for j in range(len(concepts)) if j != ix]
    rng=random.Random(int(hashlib.sha256(f'{course_code}-{mid}-{ix}-{variant}'.encode()).hexdigest()[:16],16))
    rng.shuffle(distractors)
    alt=distractors[:3]
    if variant in (0,2,3):
        options=[concepts[j][0] for j in [ix]+alt]
        if variant == 0:
            stem=f"Which concept best matches this description: {definition}?"
        elif variant == 2:
            stem=f"A business or learner is {scenario}. Which concept is being demonstrated?"
        else:
            stem=f"Select the most precise term for this case: {scenario}."
    else:
        if variant == 1:
            stem=f"Which description correctly defines {term}?"
            options=[concepts[j][1] for j in [ix]+alt]
        else:
            stem=f"Which classroom or business example best illustrates {term}?"
            options=[concepts[j][2] for j in [ix]+alt]
    correct=options[0];rng.shuffle(options)
    return {'id':f'{course_code}-{mid}-C{ix+1:02d}-V{variant+1}',
            'question':stem,'options':options,'answer':options.index(correct),
            'feedback':f'{term}: {definition}. Example: {scenario}.',
            'concept':term,'difficulty':('Foundation','Developing','Stretch')[variant%3],
            'origin':'curated-concept-variant'}

def _generate(concepts,course_code,mid):
    assert len(concepts)==10, f'{mid}: expected ten concepts'
    return [_make_q(concepts,i,v,course_code,mid) for i in range(10) for v in range(5)]

CATALOG=[]
for m in PY_MODULES:
    item=dict(m)
    item['course_id']='PYTHON'
    item['module_id']='PY'+m['id']
    item['prerequisites']=['PY'+p for p in m.get('prerequisite',[])]
    generated=_generate(PY_CONCEPTS[m['week']],'PYTHON',item['module_id'])
    inherited=[{**q,'id':f'PYTHON-{item["module_id"]}-BASE{i:02d}',
                'concept':'Original curriculum assessment','origin':'2026-inherited-draft',
                'difficulty':('Foundation','Developing','Stretch')[i%3]} for i,q in enumerate(m['questions'],1)]
    item['questions']=inherited+generated[:50-len(inherited)]
    CATALOG.append(item)
for week,title,objective,concepts in BIS_SPEC:
    mid=f'BIS{week:02d}'
    CATALOG.append({'id':mid,'module_id':mid,'course_id':'BIS','week':week,
      'title':title,'objective':objective,'lo':f'BIS-LO{(week-1)//3+1}',
      'theory':[f'**{t}**: {d.capitalize()}. Example: {s}.' for t,d,s in concepts[:7]],
      'code':f'# Business case study (Week {week})\n# {title}\n# Discuss and document: {concepts[0][2]}.',
      'summary':[f'{t}: {d}.' for t,d,_ in concepts[:3]],
      'practice':{
        'Foundation':[f'Define {t} and illustrate it with a workplace example.' for t,_,_ in concepts[:3]],
        'Developing':[f'Analyse how {t} influences organisational decisions.' for t,_,_ in concepts[3:6]],
        'Stretch':[f'Propose a governance or improvement plan applying {t}.' for t,_,_ in concepts[6:9]]},
      'questions':_generate(concepts,'BIS',mid),
      'prerequisite':[f'BIS{week-1:02d}'] if week>1 else [],
      'prerequisites':[f'BIS{week-1:02d}'] if week>1 else [],
      'reference':'https://opentextbook.site/informationsystems2019/'})

COURSES={'PYTHON':{'title':'Programming Skills by Python','level':'Level 4','duration_weeks':12,
                   'description':'Full Python programming, applied business automation, SQLite CRUD and a tested capstone.'},
         'BIS':{'title':'Business Information System & Management','level':'Level 4/5 demo','duration_weeks':12,
                'description':'Business processes, enterprise systems, BI, analytics, risk, governance and digital transformation.'}}
MODULES={m['module_id']:m for m in CATALOG}
COURSE_MODULES={course:[m for m in CATALOG if m['course_id']==course] for course in COURSES}
assert len(CATALOG)==24
assert all(len(m['questions'])==50 for m in CATALOG)
assert len({q['id'] for m in CATALOG for q in m['questions']})==1200

def validate_bank():
    issues=[]
    for m in CATALOG:
        stems=set()
        for q in m['questions']:
            if q['question'] in stems: issues.append(f'duplicate stem: {m["module_id"]}')
            stems.add(q['question'])
            if not 0<=q['answer']<len(q['options']):issues.append(q['id']+': invalid answer')
            if len(set(q['options']))!=len(q['options']):issues.append(q['id']+': repeated options')
            if not q.get('feedback'):issues.append(q['id']+': missing rationale')
    return issues
