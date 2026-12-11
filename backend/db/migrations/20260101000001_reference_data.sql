-- migrate:up
-- Reference rows every environment needs.
SET LOCAL lock_timeout = '5s';

INSERT INTO role (name, is_staff) VALUES
    ('faculty_member', FALSE),
    ('department_chair', FALSE),
    ('division_dean', FALSE),
    ('fet_member', FALSE),
    ('fet_lead', FALSE),
    ('atc', TRUE),
    ('admin', TRUE),
    ('president', TRUE),
    ('provost', TRUE),
    ('board_of_trustees', TRUE);

INSERT INTO review_type (type) VALUES
    ('annual'),
    ('advancement'),
    ('tenure'),
    ('advancement_+_tenure'),
    ('interim'),
    ('advancement_+_interim');

INSERT INTO dossier_category (label, sort_order) VALUES
    ('Action Plan for Faculty (Form E)', 1),
    ('Additional AA materials', 2),
    ('Annual Evaluations', 3),
    ('Comprehensive Review (Form D)', 4),
    ('Course observations from fellow faculty', 5),
    ('Cover letter', 6),
    ('Current curriculum vitae', 7),
    ('Division + department materials', 8),
    ('Faculty Development Plan (From the last 3 years)', 9),
    ('FET recommendation letter', 10),
    ('Letter of application', 11),
    ('Letter of support from other faculty', 12),
    ('MOUs/LOAs', 13),
    ('Response letters', 14),
    ('Sample assignments and assessments', 15),
    ('Self-evaluations (Forms A1 and A2)', 16),
    ('Student evaluations', 17),
    ('Syllabi — at least the last 3 years', 18),
    ('FET letter of dissent', 20),
    ('FET letter addendum', 21),
    ('Other', 22),
    ('Service to Snow', 23),
    ('Service to the community', 24),
    ('A&T interview synopsis', 25);

INSERT INTO doc_type (type, mime) VALUES
    ('pdf',  'application/pdf'),
    ('png',  'image/png'),
    ('jpg',  'image/jpeg'),
    ('jpeg', 'image/jpeg'),
    ('gif',  'image/gif'),
    ('webp', 'image/webp'),
    ('svg',  'image/svg+xml'),
    ('docx', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'),
    ('xlsx', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
    ('pptx', 'application/vnd.openxmlformats-officedocument.presentationml.presentation'),
    ('odt',  'application/vnd.oasis.opendocument.text'),
    ('ods',  'application/vnd.oasis.opendocument.spreadsheet'),
    ('odp',  'application/vnd.oasis.opendocument.presentation'),
    ('txt',  'text/plain'),
    ('md',   'text/markdown'),
    ('csv',  'text/csv'),
    ('json', 'application/json'),
    ('xml',  'application/xml'),
    ('html', 'text/html'),
    ('zip',  'application/zip'),
    ('mp3',  'audio/mpeg'),
    ('wav',  'audio/wav'),
    ('m4a',  'audio/mp4'),
    ('mp4',  'video/mp4'),
    ('mov',  'video/quicktime'),
    ('webm', 'video/webm');

-- Banner department code (STVDEPT) -> school, from the college's Academic Divisions
-- and Departments page. Retired "(Inactive)" codes go to the school that now holds
-- that subject. Codes missing here (AD, GNST) sync with no division.
INSERT INTO department_division (department_code, division) VALUES
    ('ART',  'Fine Arts'),                          -- Art & Architecture
    ('DANC', 'Fine Arts'),                          -- Dance
    ('MUSC', 'Fine Arts'),                          -- Music
    ('THEA', 'Fine Arts'),                          -- Theater Arts
    ('THDA', 'Fine Arts'),                          -- Theater & Dance
    ('COMM', 'Humanities'),                         -- Communication
    ('ENGL', 'Humanities'),                         -- English
    ('ENPH', 'Humanities'),                         -- English & Philosophy
    ('LALI', 'Humanities'),                         -- Languages & Linguistics
    ('BIOL', 'Natural Sciences and Mathematics'),   -- Biological Sciences
    ('CHEM', 'Natural Sciences and Mathematics'),   -- Chemistry
    ('ENCS', 'Natural Sciences and Mathematics'),   -- Computer Science & Engineering
    ('GEOL', 'Natural Sciences and Mathematics'),   -- Geology
    ('GEO',  'Natural Sciences and Mathematics'),   -- Geology (Inactive)
    ('MATH', 'Natural Sciences and Mathematics'),   -- Mathematics
    ('NR',   'Natural Sciences and Mathematics'),   -- Natural Resources
    ('PHSX', 'Natural Sciences and Mathematics'),   -- Physics
    ('PHSC', 'Natural Sciences and Mathematics'),   -- Physical Science (Inactive)
    ('BUS',  'Professional Studies'),               -- Business
    ('AGBS', 'Professional Studies'),               -- Agricultural Business (Inac), part of Business
    ('ITEC', 'Professional Studies'),               -- Information Technology, part of Business
    ('OLE',  'Professional Studies'),               -- Outdoor Leadership/Entrepreneu, part of Business
    ('CM',   'Professional Studies'),               -- Construction Management
    ('AHNA', 'Professional Studies'),               -- Health Professions
    ('NURS', 'Professional Studies'),               -- Nursing
    ('BSCI', 'Social and Behavioral Sciences'),     -- Behavioral Science
    ('EDFS', 'Social and Behavioral Sciences'),     -- Education and Family Studies
    ('EXSC', 'Social and Behavioral Sciences'),     -- Exercise Science
    ('PHED', 'Social and Behavioral Sciences'),     -- Physical Education (Inactive)
    ('SS',   'Social and Behavioral Sciences'),     -- Social Science
    ('TEG1', 'Technical Education'), -- Services & Transportation
    ('TEG2', 'Technical Education'), -- Adv Manf & Building Trades
    ('TEG3', 'Technical Education'), -- Health & Business
    ('TRAN', 'Technical Education'), -- Transportation Technology
    ('STEC', 'Technical Education'), -- Services Technology
    ('MTT',  'Technical Education'), -- Machine Tool Technology
    ('INDM', 'Technical Education'), -- Industrial Technology
    ('COSB', 'Technical Education'); -- Cosmetology/Barbering

-- migrate:down
