-- Local-only sample data. local-init.sh loads it into an empty database after
-- the migrations; deployed databases never run it.

-- Seed faculty get fake Banner ids (SEED-0001, ...). A Banner pull never takes over
-- these rows; real people come in as new-person conflicts for an admin to add.
-- The default is dropped at the end of this file.
CREATE SEQUENCE seed_banner_id;

ALTER TABLE faculty
ALTER COLUMN banner_id SET DEFAULT 'SEED-' || LPAD(nextval('seed_banner_id')::TEXT, 4, '0');

INSERT INTO faculty (first_name, last_name, email, department, division, tenure_status, role_id, rank) VALUES
    ('Margaret', 'Holt (past and pres)',  'margaret.holt@college.edu',        'English',                'Seed',      'Tenured',  1, 'Associate Professor'),
    ('David',    'Clark',        'david.clark@college.edu',          'Mathematics',            'Seed',            'On Track', 1, 'Assistant Professor'),
    ('Laura',    'Parker',       'laura.parker@college.edu',         'Biology',                'Seed',            'On Track', 1, 'Assistant Professor'),
    ('Thomas',   'Barnes',       'thomas.barnes@college.edu',        'History',                'Seed',      'Tenured',  1, 'Professor'),
    ('Carol',    'Reed',         'carol.reed@college.edu',           'Computer Science',       'Seed',            'On Track', 1, 'Assistant Professor'),
    ('Robert',   'Grant',        'robert.grant@college.edu',         'Nursing',                'Seed', 'Tenured',  1, 'Professor'),
    ('Sandra',   'Foster',       'sandra.foster@college.edu',        'Education',              'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Edward',   'Stone',        'edward.stone@college.edu',         'Chemistry',              'Seed',            'Tenured',  1, 'Associate Professor'),
    ('Patricia', 'Warren',       'patricia.warren@college.edu',      'Psychology',             'Seed', 'On Track', 1, 'Assistant Professor'),
    ('James',    'Wheeler',      'james.wheeler@college.edu',        'English',                'Seed',      'Tenured',  1, 'Associate Professor'),
    ('John',     'Doe',          'john.doe@college.edu',             'English',                'Seed',      'On Track', 1, 'Associate Professor'),
    ('Jane',     'Doe',          'jane.doe@college.edu',             'English',                'Seed',      'On Track', 1, 'Assistant Professor'),
    ('Joseph',   'Christensen (past and pres)', 'joseph.christensen@college.edu', 'English',                'Seed',      'Tenured',  1, 'Associate Professor'),
    ('Emma',     'Hansen',       'emma.hansen@college.edu',          'English',                'Seed',      'On Track', 1, 'Instructor'),
    ('Mary',     'Larsen',       'mary.larsen@college.edu',          'English',                'Seed',      'Ineligible', 1, 'Lecturer'),
    ('John',     'Olsen (past and pres)', 'john.olsen@college.edu',           'History',                'Seed',      'Tenured',  1, 'Associate Professor'),
    ('Jane',     'Peterson',     'jane.peterson@college.edu',        'History',                'Seed',      'On Track', 1, 'Assistant Professor'),
    ('Heber',    'Jensen (past and pres)', 'heber.jensen@college.edu',        'History',                'Seed',      'Tenured',  1, 'Associate Professor'),
    ('Eliza',    'Nielsen',      'eliza.nielsen@college.edu',        'History',                'Seed',      'On Track', 1, 'Instructor'),
    ('Samuel',   'Sorensen',     'samuel.sorensen@college.edu',      'History',                'Seed',      'Ineligible', 1, 'Lecturer'),
    ('John',     'Erickson',     'john.erickson@college.edu',        'Communication',          'Seed',      'Tenured',  1, 'Associate Professor'),
    ('Jane',     'Benson',       'jane.benson@college.edu',          'Communication',          'Seed',      'On Track', 1, 'Assistant Professor'),
    ('Daniel',   'Lund (past and pres)',  'daniel.lund@college.edu',          'Communication',          'Seed',      'Tenured',  1, 'Associate Professor'),
    ('Sarah',    'Mortensen',    'sarah.mortensen@college.edu',      'Communication',          'Seed',      'On Track', 1, 'Instructor'),
    ('Rebecca',  'Christiansen', 'rebecca.christiansen@college.edu', 'Communication',          'Seed',      'Ineligible', 1, 'Lecturer'),
    ('John',     'Call (past and pres)',  'john.call@college.edu',            'Mathematics',            'Seed',            'Tenured',  1, 'Associate Professor'),
    ('Jane',     'Barlow',       'jane.barlow@college.edu',          'Mathematics',            'Seed',            'On Track', 1, 'Assistant Professor'),
    ('Benjamin', 'Bingham (past and pres)', 'benjamin.bingham@college.edu',   'Mathematics',            'Seed',            'Tenured',  1, 'Associate Professor'),
    ('Abigail',  'Cardon',       'abigail.cardon@college.edu',       'Mathematics',            'Seed',            'On Track', 1, 'Instructor'),
    ('Rachel',   'Dalton',       'rachel.dalton@college.edu',        'Mathematics',            'Seed',            'Ineligible', 1, 'Lecturer'),
    ('John',     'Farnsworth (past)', 'john.farnsworth@college.edu',   'Biology',                'Seed',            'Tenured',  1, 'Associate Professor'),
    ('Jane',     'Hales',        'jane.hales@college.edu',           'Biology',                'Seed',            'On Track', 1, 'Assistant Professor'),
    ('Isaac',    'Hatch (past)', 'isaac.hatch@college.edu',          'Biology',                'Seed',            'Tenured',  1, 'Associate Professor'),
    ('Leah',     'Judd',         'leah.judd@college.edu',            'Biology',                'Seed',            'On Track', 1, 'Instructor'),
    ('Jacob',    'Lyman',        'jacob.lyman@college.edu',          'Biology',                'Seed',            'Ineligible', 1, 'Lecturer'),
    ('Hannah',   'Marriott (past and pres)', 'hannah.marriott@college.edu',   'Biology',                'Seed',            'Tenured',  1, 'Associate Professor'),
    ('John',     'Maughan',      'john.maughan@college.edu',         'Chemistry',              'Seed',            'On Track', 1, 'Assistant Professor'),
    ('Jane',     'Nielson (past and pres)', 'jane.nielson@college.edu',       'Chemistry',              'Seed',            'Tenured',  1, 'Associate Professor'),
    ('Hyrum',    'Pace',         'hyrum.pace@college.edu',           'Chemistry',              'Seed',            'On Track', 1, 'Instructor'),
    ('John',     'Packer',       'john.packer@college.edu',          'Computer Science',       'Seed',            'Ineligible', 1, 'Lecturer'),
    ('Jane',     'Parry (no team)', 'jane.parry@college.edu',        'Computer Science',       'Seed',            'Tenured',  1, 'Associate Professor'),
    ('John',     'Redd',         'john.redd@college.edu',            'Nursing',                'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Jane',     'Romney (past)', 'jane.romney@college.edu',         'Nursing',                'Seed', 'Tenured',  1, 'Associate Professor'),
    ('William',  'Sessions',     'william.sessions@college.edu',     'Nursing',                'Seed', 'On Track', 1, 'Instructor'),
    ('Ruth',     'Smoot',        'ruth.smoot@college.edu',           'Nursing',                'Seed', 'Ineligible', 1, 'Lecturer'),
    ('Emily',    'Snow (past and pres)',  'emily.snow@college.edu',           'Nursing',                'Seed', 'Tenured',  1, 'Associate Professor'),
    ('Charles',  'Tanner',       'charles.tanner@college.edu',       'Nursing',                'Seed', 'On Track', 1, 'Assistant Professor'),
    ('John',     'Thatcher',     'john.thatcher@college.edu',        'Allied Health',          'Seed', 'Tenured',  1, 'Professor'),
    ('Jane',     'Udall',        'jane.udall@college.edu',           'Allied Health',          'Seed', 'On Track', 1, 'Instructor'),
    ('Thomas',   'Wadsworth',    'thomas.wadsworth@college.edu',     'Allied Health',          'Seed', 'Ineligible', 1, 'Lecturer'),
    ('Margaret', 'Woolley',      'margaret.woolley@college.edu',     'Allied Health',          'Seed', 'Tenured',  1, 'Associate Professor'),
    ('Michael',  'Kimball',      'michael.kimball@college.edu',      'Allied Health',          'Seed', 'On Track', 1, 'Assistant Professor'),
    ('John',     'Pratt',        'john.pratt@college.edu',           'Nutrition',              'Seed', 'Tenured',  1, 'Professor'),
    ('Jane',     'Cannon',       'jane.cannon@college.edu',          'Nutrition',              'Seed', 'On Track', 1, 'Instructor'),
    ('Linda',    'Richards',     'linda.richards@college.edu',       'Nutrition',              'Seed', 'Ineligible', 1, 'Lecturer'),
    ('Richard',  'Woodruff (no team)', 'richard.woodruff@college.edu',  'Nutrition',              'Seed', 'Tenured',  1, 'Associate Professor'),
    ('John',     'Hinckley',     'john.hinckley@college.edu',        'Psychology',             'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Jane',     'Ballard',      'jane.ballard@college.edu',         'Psychology',             'Seed', 'Tenured',  1, 'Professor'),
    ('Susan',    'Rasband',      'susan.rasband@college.edu',        'Psychology',             'Seed', 'On Track', 1, 'Instructor'),
    ('Joseph',   'Steed',        'joseph.steed@college.edu',         'Psychology',             'Seed', 'Ineligible', 1, 'Lecturer'),
    ('Emma',     'Cutler (past)', 'emma.cutler@college.edu',         'Psychology',             'Seed', 'Tenured',  1, 'Associate Professor'),
    ('Mary',     'Cowley',       'mary.cowley@college.edu',          'Psychology',             'Seed', 'On Track', 1, 'Assistant Professor'),
    ('John',     'Fowles',       'john.fowles@college.edu',          'Education',              'Seed', 'Tenured',  1, 'Professor'),
    ('Jane',     'Ivory',        'jane.ivory@college.edu',           'Education',              'Seed', 'On Track', 1, 'Instructor'),
    ('Heber',    'Mabey',        'heber.mabey@college.edu',          'Education',              'Seed', 'Ineligible', 1, 'Lecturer'),
    ('Eliza',    'Peay',         'eliza.peay@college.edu',           'Education',              'Seed', 'Tenured',  1, 'Associate Professor'),
    ('Samuel',   'Pendleton',    'samuel.pendleton@college.edu',     'Education',              'Seed', 'On Track', 1, 'Assistant Professor'),
    ('John',     'Phelps',       'john.phelps@college.edu',          'Sociology',              'Seed', 'Tenured',  1, 'Professor'),
    ('Jane',     'Pitcher',      'jane.pitcher@college.edu',         'Sociology',              'Seed', 'On Track', 1, 'Instructor'),
    ('Daniel',   'Spendlove',    'daniel.spendlove@college.edu',     'Sociology',              'Seed', 'Ineligible', 1, 'Lecturer'),
    ('John',     'Stoddard',     'john.stoddard@college.edu',        'Art',                    'Seed',       'Tenured',  1, 'Associate Professor'),
    ('Jane',     'Yarn',         'jane.yarn@college.edu',            'Art',                    'Seed',       'On Track', 1, 'Assistant Professor'),
    ('Sarah',    'Westwood',     'sarah.westwood@college.edu',       'Art',                    'Seed',       'Tenured',  1, 'Professor'),
    ('Rebecca',  'Broadbent',    'rebecca.broadbent@college.edu',    'Art',                    'Seed',       'On Track', 1, 'Instructor'),
    ('Benjamin', 'Clawson',      'benjamin.clawson@college.edu',     'Art',                    'Seed',       'Ineligible', 1, 'Lecturer'),
    ('Abigail',  'Farrer (no team)', 'abigail.farrer@college.edu',    'Art',                    'Seed',       'Tenured',  1, 'Associate Professor'),
    ('John',     'Thurston',     'john.thurston@college.edu',        'Music',                  'Seed',       'On Track', 1, 'Assistant Professor'),
    ('Jane',     'Ashby (past)', 'jane.ashby@college.edu',           'Music',                  'Seed',       'Tenured',  1, 'Associate Professor'),
    ('Rachel',   'Bagley',       'rachel.bagley@college.edu',        'Music',                  'Seed',       'On Track', 1, 'Instructor'),
    ('Isaac',    'Bennion',      'isaac.bennion@college.edu',        'Music',                  'Seed',       'Ineligible', 1, 'Lecturer'),
    ('Leah',     'Bringhurst (no team)', 'leah.bringhurst@college.edu', 'Music',                  'Seed',       'Tenured',  1, 'Associate Professor'),
    ('John',     'Calder',       'john.calder@college.edu',          'Theatre',                'Seed',       'On Track', 1, 'Assistant Professor'),
    ('Jane',     'Despain',      'jane.despain@college.edu',         'Theatre',                'Seed',       'Tenured',  1, 'Professor'),
    ('Jacob',    'Esplin',       'jacob.esplin@college.edu',         'Theatre',                'Seed',       'On Track', 1, 'Instructor'),
    ('Hannah',   'Farley',       'hannah.farley@college.edu',        'Theatre',                'Seed',       'Ineligible', 1, 'Lecturer'),
    ('John',     'Grow',         'john.grow@college.edu',            'Business',               'Seed', 'Tenured',  1, 'Associate Professor'),
    ('Jane',     'Hunsaker',     'jane.hunsaker@college.edu',        'Business',               'Seed', 'On Track', 1, 'Assistant Professor'),
    ('William',  'Iverson',      'william.iverson@college.edu',      'Business',               'Seed', 'Tenured',  1, 'Professor'),
    ('Ruth',     'Jorgensen',    'ruth.jorgensen@college.edu',       'Business',               'Seed', 'On Track', 1, 'Instructor'),
    ('Emily',    'Knudsen',      'emily.knudsen@college.edu',        'Business',               'Seed', 'Ineligible', 1, 'Lecturer'),
    ('Charles',  'Leavitt',      'charles.leavitt@college.edu',      'Business',               'Seed', 'Tenured',  1, 'Associate Professor'),
    ('John',     'Mathis',       'john.mathis@college.edu',          'Accounting',             'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Jane',     'Naylor',       'jane.naylor@college.edu',          'Accounting',             'Seed', 'Tenured',  1, 'Professor'),
    ('Michael',  'Orton',        'michael.orton@college.edu',        'Accounting',             'Seed', 'On Track', 1, 'Instructor'),
    ('Linda',    'Ashment',      'linda.ashment@college.edu',        'Accounting',             'Seed', 'Ineligible', 1, 'Lecturer'),
    ('Richard',  'Bair (no team)', 'richard.bair@college.edu',       'Accounting',             'Seed', 'Tenured',  1, 'Associate Professor'),
    ('John',     'Calderwood',   'john.calderwood@college.edu',      'Information Technology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Jane',     'Draper',       'jane.draper@college.edu',          'Information Technology', 'Seed', 'Tenured',  1, 'Professor'),
    ('Susan',    'Eyre',         'susan.eyre@college.edu',           'Information Technology', 'Seed', 'On Track', 1, 'Instructor'),
    ('Joseph',   'Gardiner',     'joseph.gardiner@college.edu',      'Information Technology', 'Seed', 'Ineligible', 1, 'Lecturer'),
    ('Nathan',   'Reeves',       'n.reeves@college.edu',             'English',                'Seed',      'Tenured',  1, 'Associate Professor'),
    ('Helen',    'Gibson',       'h.gibson@college.edu',             'Mathematics',            'Seed',            'Tenured',  1, 'Associate Professor'),
    ('Brian',    'Olson',        'b.olson@college.edu',              'History',                'Seed',      'Tenured',  1, 'Professor'),
    ('Monica',   'Fleming',      'kaden.baxter@students.snow.edu',   'Biology',                'Seed',            'Tenured',  1, 'Professor');

-- Seed department chairs needed for review responses in these departments.
INSERT INTO faculty (first_name, last_name, email, department, division, tenure_status, role_id, rank) VALUES
    ('David', 'Archer', 'david.archer@college.edu', 'Biology', 'Seed', 'Tenured',
     (SELECT id FROM role WHERE name = 'faculty_member'), 'Professor'),
    ('Susan', 'Carter', 'susan.carter@college.edu', 'Education', 'Seed', 'Tenured',
     (SELECT id FROM role WHERE name = 'faculty_member'), 'Professor');

-- Current chair and dean offices (employment identity remains faculty_member).
-- Seed faculty share one 'Seed' division, so Fleming is its only dean.
INSERT INTO faculty_office (faculty_id, office, department, division, started_on) VALUES
    ((SELECT id FROM faculty WHERE email = 'jane.ballard@college.edu'),
     'department_chair', 'Psychology', 'Seed', DATE '2020-08-01'),
    ((SELECT id FROM faculty WHERE email = 'n.reeves@college.edu'),
     'department_chair', 'English', 'Seed', DATE '2020-08-01'),
    ((SELECT id FROM faculty WHERE email = 'h.gibson@college.edu'),
     'department_chair', 'Mathematics', 'Seed', DATE '2020-08-01'),
    ((SELECT id FROM faculty WHERE email = 'david.archer@college.edu'),
     'department_chair', 'Biology', 'Seed', DATE '2020-08-01'),
    ((SELECT id FROM faculty WHERE email = 'susan.carter@college.edu'),
     'department_chair', 'Education', 'Seed', DATE '2020-08-01'),
    ((SELECT id FROM faculty WHERE email = 'jane.naylor@college.edu'),
     'department_chair', 'Accounting', 'Seed', DATE '2020-08-01'),
    ((SELECT id FROM faculty WHERE email = 'kaden.baxter@students.snow.edu'),
     'division_dean', NULL, 'Seed', DATE '2020-08-01');

-- Scenario checklist candidates: last_name encodes pipeline stage (see README-TESTING.md).
INSERT INTO faculty (first_name, last_name, email, department, division, tenure_status, role_id, rank) VALUES
    ('Alex',     '01 NoFET Unstarted', 'scenario.01@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Blair',    '02 NoFET Partial',   'scenario.02@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Casey',    '03 FET NoDossier',   'scenario.03@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Drew',     '04 FET Partial',     'scenario.04@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Ellis',    '05 Shared FET',      'scenario.05@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Finley',   '06 PastDue Locked',  'scenario.06@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Gray',     '07 Obs Done',        'scenario.07@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Harper',   '08 CompReview',      'scenario.08@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Indigo',   '09 LoR Done',        'scenario.09@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Jordan',   '10 CandResp LoR',    'scenario.10@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Kelly',    '11 DeanChair LoR',   'scenario.11@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Logan',    '12 AllResp Idle',    'scenario.12@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Morgan',   '13 Letter Revised',  'scenario.13@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Noah',     '14 Not Revised',     'scenario.14@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Oakley',   '15 Has Dissent',     'scenario.15@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Parker',   '16 No Dissent',      'scenario.16@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Quinn',    '17 To A&T',          'scenario.17@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Riley',    '18 To Provost',      'scenario.18@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Sawyer',   '19 To President',    'scenario.19@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor'),
    ('Taylor',   '20 To BoT',          'scenario.20@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Associate Professor'),
    ('Union',    '21 BoT Done',        'scenario.21@college.edu', 'Biology', 'Seed', 'Tenured',  1, 'Associate Professor'),
    ('Vera',     '22 PastDossier 1 w/dissent', 'scenario.22@college.edu', 'Biology', 'Seed', 'Tenured',  1, 'Associate Professor'),
    ('Wade',     '23 PastDossier 2',   'scenario.23@college.edu', 'Biology', 'Seed', 'Tenured',  1, 'Associate Professor'),
    ('Xander',   '24 PastDossier 3',   'scenario.24@college.edu', 'Biology', 'Seed', 'Tenured',  1, 'Associate Professor');

-- Advancement card scenarios. Dates are set for fall 2026: ten finished
-- semesters, the interim semester itself, or seven years of employment.
INSERT INTO faculty (
    first_name, last_name, email, department, division, tenure_status, role_id, rank,
    first_hire_date, rank_started_on, has_terminal_degree,
    advancement_opt_in, advancement_opt_in_changed_at
) VALUES
    ('Avery',  '25 Advancement Alone', 'scenario.25@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor',
     DATE '2021-08-18', DATE '2021-08-18', TRUE, NULL, NULL),
    ('Blake',  '26 Interim Assistant', 'scenario.26@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Instructor',
     DATE '2025-08-18', DATE '2025-08-18', FALSE, NULL, NULL),
    ('Cameron','27 Tenure Associate',  'scenario.27@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor',
     DATE '2019-08-19', DATE '2019-08-19', TRUE, NULL, NULL),
    ('Devon',  '28 Applied No FET',    'scenario.28@college.edu', 'Biology', 'Seed', 'On Track', 1, 'Assistant Professor',
     DATE '2021-08-18', DATE '2021-08-18', TRUE, TRUE, TIMESTAMPTZ '2026-09-15 15:00:00+00');

INSERT INTO staff (first_name, last_name, email, role_id) VALUES
    ('Richard',  'Holloway', 'r.holloway@college.edu', 9),
    ('Susan',    'Mercer',   's.mercer@college.edu',   10),
    ('Barbara',  'Chapman',  'b.chapman@college.edu',  7),
    ('Leo',      'Griffith', 'l.griffith@college.edu', 8),
    ('Diane',    'Crawford', 'd.crawford@college.edu', 6),
    ('Stu',      'IT1',      'stu.it1@snow.edu',       7),
    ('Stu',      'IT2',      'stu.it2@snow.edu',       7),
    ('Stu',      'IT5',      'stu.it5@snow.edu',       7);

INSERT INTO staff_role (staff_id, role_id, granted_at)
SELECT id, role_id, NULL FROM staff;

INSERT INTO doc (doctype_id, category_id, faculty_id, name, file_path, is_submitted, created_by_faculty_id, updated_by_faculty_id) VALUES
    (1, 1,  2, 'Cover Letter - Clark',              'seed-001.txt', TRUE,  2, 2),
    (1, 2,  2, 'Curriculum Vitae - Clark',          'seed-002.txt', TRUE,  2, 2),
    (1, 4,  2, 'Faculty Development Plan - Clark',  'seed-003.txt', TRUE,  2, 2),
    (1, 5,  2, 'Self-Evaluation A1 (in person/IVC) - Clark',        'seed-004.txt', TRUE,  2, 2),
    (1, 6,  2, 'Syllabus MATH 1050 - Clark',        'seed-005.txt', TRUE,  2, 2),
    (1, 12, 2, 'Letter of Application - Clark',     'seed-006.txt', TRUE,  2, 2),
    (1, 5,  3, 'Self-Evaluation A1 (in person/IVC) - Parker',       'seed-007.txt', FALSE, 3, 3),
    (1, 17, 3, 'Comprehensive Review Form D - Parker', 'seed-008.txt', FALSE, 3, 3),
    (1, 5,  5, 'Self-Evaluation A1 (in person/IVC) - Reed',         'seed-009.txt', FALSE, 5, 5),
    (1, 6,  5, 'Syllabus CS 2450 - Reed',           'seed-010.txt', FALSE, 5, 5),
    (1, 1,  9, 'Cover Letter - Warren',             'seed-011.txt', TRUE,  9, 9),
    (1, 2,  9, 'Curriculum Vitae - Warren',         'seed-012.txt', TRUE,  9, 9),
    (1, 4,  9, 'Faculty Development Plan - Warren', 'seed-013.txt', TRUE,  9, 9),
    (1, 12, 9, 'Letter of Application - Warren',    'seed-014.txt', TRUE,  9, 9);

INSERT INTO doc (doctype_id, category_id, faculty_id, name, file_path, is_submitted, created_at, created_by_faculty_id, updated_by_faculty_id) VALUES
    (1, 3,  2, 'MOU 2025-26 - Clark',               'seed-015.txt', TRUE,  '2025-08-15T12:00:00Z', 2, 2),
    (1, 3,  2, 'MOU 2024-25 - Clark',               'seed-016.txt', TRUE,  '2024-08-15T12:00:00Z', 2, 2),
    (1, 5,  2, 'Self-Evaluation A2 (online) - Clark',        'seed-017.txt', TRUE,  '2026-01-04T15:00:00Z', 2, 2),
    (1, 15, 2, 'Sample Assignment - Clark',         'seed-018.txt', TRUE,  '2026-01-05T16:00:00Z', 2, 2),
    (1, 9,  2, 'Letter of Support - Clark',         'seed-019.txt', TRUE,  '2026-01-07T10:00:00Z', 2, 2),
    (1, 8,  2, 'Course Observation Form C - Clark', 'seed-020.txt', TRUE,  '2026-02-14T18:00:00Z', 2, 2),
    (1, 10, 2, 'Division Materials - Clark',        'seed-021.txt', TRUE,  '2026-01-08T09:00:00Z', 2, 2),
    (1, 11, 2, 'Other Material - Clark',            'seed-022.txt', TRUE,  '2026-01-09T09:00:00Z', 2, 2),
    (1, 13, 2, 'Annual Review 2025-26 Clark',   'seed-023.txt', TRUE,  '2026-04-10T12:00:00Z', 2, 2),
    (1, 15, 2, 'Action Plan Form E - Clark',        'seed-025.txt', TRUE,  '2026-04-15T12:00:00Z', 2, 2),
    (1, 16, 2, 'Additional AA Material - Clark',    'seed-026.txt', TRUE,  '2026-04-16T12:00:00Z', 2, 2),
    (1, 17, 2, 'Comprehensive Review Form D Clark', 'seed-027.txt', TRUE,  '2026-03-01T12:00:00Z', 2, 2),
    (1, 10, 2, 'FET Recommendation - Clark',        'seed-028.txt', TRUE,  '2026-03-20T12:00:00Z', 4, 4),
    (1, 14, 2, 'Response Letter - Clark',           'seed-029.txt', TRUE,  '2026-04-01T12:00:00Z', 2, 2);

INSERT INTO dossier (faculty_id, created_date, submitted_at) VALUES
    (2, '2026-08-25', '2026-09-01T12:00:00Z'),
    (3, '2026-08-25', '2026-09-01T12:00:00Z'),
    (5, '2026-08-25', '2026-09-01T12:00:00Z'),
    (7, '2026-08-25', '2026-09-01T12:00:00Z'),
    (9, '2026-08-25', '2026-09-01T12:00:00Z'),
    (12, '2026-08-25', '2026-09-01T12:00:00Z'),
    (32, '2026-08-25', '2026-09-01T12:00:00Z'),
    (11, '2026-08-25', '2026-09-01T12:00:00Z');

INSERT INTO dossier_doc (dossier_id, doc_id) VALUES
    (1, 1),
    (1, 2),
    (1, 3),
    (1, 4),
    (1, 5),
    (1, 6),
    (2, 7),
    (2, 8),
    (3, 9),
    (3, 10),
    (5, 11),
    (5, 12),
    (5, 13),
    (5, 14),
    (1, 15),
    (1, 16),
    (1, 17),
    (1, 18),
    (1, 19),
    (1, 20),
    (1, 21),
    (1, 22),
    (1, 23),
    (1, 24),
    (1, 25),
    (1, 26),
    (1, 27),
    (1, 28);

INSERT INTO dossier_folder (dossier_id, category_id, parent_id, name) VALUES
    (1, 18, NULL, 'Fall 2025'),
    (1, 18, 1, 'MATH 1050'),
    (1, 18, NULL, 'Spring 2026');

INSERT INTO doc (
    doctype_id,
    category_id,
    faculty_id,
    name,
    file_path,
    is_submitted,
    created_at,
    created_by_faculty_id,
    updated_by_faculty_id,
    folder_id
) VALUES
    (1, 18, 2, 'Syllabus MATH 1050 Fall 2025', 'seed-030.txt', TRUE, '2026-08-20T12:00:00Z', 2, 2, 2);

INSERT INTO dossier_doc (dossier_id, doc_id) VALUES
    (1, 29);

INSERT INTO doc (
    doctype_id,
    category_id,
    faculty_id,
    name,
    file_path,
    is_submitted,
    created_at,
    created_by_faculty_id,
    updated_by_faculty_id
) VALUES (
    (SELECT id FROM doc_type WHERE type = 'pdf'),
    (SELECT id FROM dossier_category WHERE label = 'Course observations from fellow faculty'),
    2,
    'Course Observation Form C - Stone',
    'seed-031.pdf',
    TRUE,
    '2026-11-12T18:00:00Z',
    8,
    8
);

INSERT INTO dossier_doc (dossier_id, doc_id) VALUES
    (1, 30);

-- Give the four review examples one submitted document in every dossier section.
WITH target_faculty (faculty_id, display_name, file_slug, fet_lead_id) AS (
    VALUES
        (12, 'Jane Doe', 'jane-doe', 4),
        (32, 'Jane Hales', 'jane-hales', 6),
        (11, 'John Doe', 'john-doe', 4),
        (7,  'Sandra Foster', 'sandra-foster', 4)
), new_docs AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path,
        is_submitted, is_locked, created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        category.id,
        target.faculty_id,
        LEFT(target.display_name || ' - ' || category.label, 64),
        'seed-' || target.file_slug || '-' || LPAD(category.sort_order::TEXT, 2, '0') || '.txt',
        TRUE,
        category.label = 'Action Plan for Faculty (Form E)',
        CASE WHEN category.sort_order = 10 THEN target.fet_lead_id ELSE target.faculty_id END,
        CASE WHEN category.sort_order = 10 THEN target.fet_lead_id ELSE target.faculty_id END
    FROM target_faculty target
    CROSS JOIN dossier_category category
    WHERE category.label <> 'FET letter of dissent'
      AND category.label <> 'FET letter addendum'
      AND category.label <> 'Letter of application'
    RETURNING id, faculty_id
)
INSERT INTO dossier_doc (dossier_id, doc_id)
SELECT dossier.id, new_docs.id
FROM new_docs
JOIN dossier ON dossier.faculty_id = new_docs.faculty_id;

-- Mark Carol Reed's existing dossier documents as submitted, then fill the remaining sections for Carol and David.
UPDATE doc
SET is_submitted = TRUE,
    updated_by_faculty_id = faculty_id
WHERE faculty_id = 5
  AND id IN (9, 10);

WITH target_faculty (faculty_id, display_name, file_slug) AS (
    VALUES
        (2, 'David Clark', 'david-clark'),
        (5, 'Carol Reed', 'carol-reed'),
        (9, 'Patricia Warren', 'patricia-warren')
), new_docs AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path,
        is_submitted, is_locked, created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        category.id,
        target.faculty_id,
        LEFT(target.display_name || ' - ' || category.label, 64),
        'seed-' || target.file_slug || '-' || LPAD(category.sort_order::TEXT, 2, '0') || '.txt',
        TRUE,
        category.label = 'Action Plan for Faculty (Form E)',
        target.faculty_id,
        target.faculty_id
    FROM target_faculty target
    JOIN dossier ON dossier.faculty_id = target.faculty_id
    CROSS JOIN dossier_category category
    WHERE category.label <> 'FET letter of dissent'
      AND category.label <> 'FET letter addendum'
      AND category.label <> 'Letter of application'
      AND NOT EXISTS (
        SELECT 1
        FROM dossier_doc existing_link
        JOIN doc existing_doc ON existing_doc.id = existing_link.doc_id
        WHERE existing_link.dossier_id = dossier.id
          AND existing_doc.category_id = category.id
          AND existing_doc.is_submitted
    )
    RETURNING id, faculty_id
)
INSERT INTO dossier_doc (dossier_id, doc_id)
SELECT dossier.id, new_docs.id
FROM new_docs
JOIN dossier ON dossier.faculty_id = new_docs.faculty_id;

-- Packets A&T has sent on start at Recommend for the Provost and President, with no decision time.
INSERT INTO review (type_id, dossier_id, pres_approve, provost_forward, bot_approve, at_forward, fet_forward, fet_forward_changed_at, date_started, date_due, created_by_faculty_id, updated_by_faculty_id) VALUES
    (2, 1, FALSE, FALSE, FALSE, FALSE, FALSE, NULL, '2026-09-08', '2027-05-09', 2, 2),
    (1, 2, FALSE, FALSE, FALSE, FALSE, FALSE, NULL, '2026-09-02', '2027-04-15', 3, 3),
    (1, 3, FALSE, FALSE, FALSE, FALSE, FALSE, NULL, '2026-09-02', '2027-04-15', 5, 5),
    (1, 4, TRUE,  TRUE,  FALSE, FALSE, FALSE, NULL, '2026-09-02', '2026-12-12', 7, 7),
    (3, 5, FALSE, FALSE, FALSE, FALSE, FALSE, NULL, '2026-09-08', '2027-05-09', 9, 9),
    (2, 6, FALSE, FALSE, FALSE, FALSE, TRUE,  TIMESTAMPTZ '2026-09-18 18:00:00+00', '2026-09-08', '2026-11-15', 12, 12),
    (2, 7, TRUE,  TRUE,  FALSE, TRUE,  TRUE,  TIMESTAMPTZ '2026-09-19 18:00:00+00', '2026-09-08', '2026-11-20', 32, 32),
    (3, 8, TRUE,  TRUE,  FALSE, TRUE,  TRUE,  TIMESTAMPTZ '2026-09-20 18:00:00+00', '2026-09-01', '2026-12-01', 11, 11);

INSERT INTO staff_review (staff_id, role_id, review_id) VALUES
    (1, 9,  1),
    (2, 10, 1),
    (4, 7,  1),
    (1, 9,  2),
    (1, 9,  3),
    (1, 9,  4),
    (2, 10, 4),
    (1, 9,  5),
    (2, 10, 5),
    (4, 7,  5);

INSERT INTO fac_review (fac_id, role_id, review_id) VALUES
    (2,  1, 1),
    (1,  4, 1),
    (4,  5, 1),
    (8,  4, 1),
    (3,  1, 2),
    (5,  1, 3),
    (7,  1, 4),
    (9,  1, 5),
    (58, 2, 5),
    (63, 3, 5),
    (102, 2, 2),
    (103, 3, 3),
    (12, 1, 6),
    (32, 1, 7),
    (11, 1, 8),
    (4,  5, 8),
    (10, 4, 8);

-- Assign FET leads and members to Sandra Foster, Jane Doe, Jane Hales, and John Doe.
INSERT INTO fac_review (fac_id, role_id, review_id) VALUES
    (4, 5, 4), (8, 4, 4), (64, 4, 4),
    (4, 5, 6), (10, 4, 6), (8, 4, 6),
    (6, 5, 7), (8, 4, 7), (31, 4, 7),
    (8, 4, 8);

-- FET leads and members start with the standard 6 month access window.
UPDATE fac_review
SET access_ends_at = NOW() + INTERVAL '6 months'
WHERE role_id IN (4, 5);

-- All assigned FET members agreed before their letters were sent.
UPDATE fac_review
SET lor_approval_status = TRUE,
    lor_approval_decided_at = '2026-09-17T18:00:00Z'
WHERE review_id IN (1, 4, 6, 7, 8)
  AND role_id IN (4, 5);

INSERT INTO course_observation (
    fac_review_id, source, status, payload, course_observed, observed_on, submitted_at,
    created_by_faculty_id, updated_by_faculty_id
) VALUES
    (2, 'form', 'submitted', '{
        "facultyName":"David Clark","courseObserved":"ENGL 1010","date":"2026-10-14",
        "formType":"c1","numberOfStudents":"22","dayTimeRoom":"MWF 9:00 AM, HU 210",
        "criteria":[
            {"moments":"Outcomes posted and activities matched the day plan.","comments":"","rating":"Meets Expectations"},
            {"moments":"Socratic questioning kept engagement high throughout.","comments":"","rating":"Exceeds Expectations"},
            {"moments":"Materials and discussion prompts were ready at the start of class.","comments":"","rating":"Meets Expectations"},
            {"moments":"Questions were addressed clearly and redirected to the group.","comments":"","rating":"Meets Expectations"}
        ],
        "strengths":"Varied discussion formats and strong questioning.","questions":"","suggestions":"Continue varied discussion formats.","additionalComments":""
    }'::jsonb, 'ENGL 1010', '2026-10-14', '2026-10-14T18:00:00Z', 1, 1),
    (3, 'form', 'submitted', '{
        "facultyName":"David Clark","courseObserved":"HIST 2200","date":"2026-10-21",
        "formType":"c1","numberOfStudents":"28","dayTimeRoom":"TR 1:00 PM, HU 118",
        "criteria":[
            {"moments":"Primary sources were tied to lecture themes.","comments":"","rating":"Meets Expectations"},
            {"moments":"Front rows participated; back rows were uneven.","comments":"Consider seating changes.","rating":"Meets Expectations"},
            {"moments":"Slides and source packets were sequenced with the lecture.","comments":"","rating":"Meets Expectations"},
            {"moments":"Instructions for the source activity were clear.","comments":"","rating":"Meets Expectations"}
        ],
        "strengths":"Connecting documents to course themes.","questions":"","suggestions":"Consider seating arrangement changes.","additionalComments":""
    }'::jsonb, 'HIST 2200', '2026-10-21', '2026-10-21T18:00:00Z', 4, 4);

INSERT INTO course_observation (
    fac_review_id, source, status, doc_id, submitted_at,
    created_by_faculty_id, updated_by_faculty_id
) VALUES
    (4, 'file', 'submitted', 31, '2026-11-12T18:00:00Z', 8, 8);

-- Seed one submitted classroom observation from every assigned FET team member.
WITH observation_team AS (
    SELECT
        fr.id AS fac_review_id,
        review.id AS review_id,
        fr.fac_id AS observer_id,
        candidate.first_name || ' ' || candidate.last_name AS candidate_name,
        CASE dossier.faculty_id
            WHEN 7 THEN 'EDUC 2100'
            WHEN 12 THEN 'ENGL 2100'
            WHEN 32 THEN 'BIOL 1610'
            WHEN 11 THEN 'ENGL 3010'
        END AS course_name,
        CASE WHEN fr.role_id = 5 THEN DATE '2026-09-15' ELSE DATE '2026-09-18' END AS observed_date
    FROM fac_review fr
    JOIN review ON review.id = fr.review_id
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty candidate ON candidate.id = dossier.faculty_id
    WHERE review.id IN (4, 6, 7, 8)
      AND fr.role_id IN (4, 5)
)
INSERT INTO course_observation (
    content, fac_review_id, source, status, payload, course_observed, observed_on,
    submitted_at, created_by_faculty_id, updated_by_faculty_id
)
SELECT
    'Submitted classroom observation for ' || candidate_name || ' in ' || course_name || '.',
    fac_review_id,
    'form',
    'submitted',
    jsonb_build_object(
        'formType', 'c1',
        'facultyName', candidate_name,
        'courseObserved', course_name,
        'date', observed_date::TEXT,
        'numberOfStudents', '24',
        'dayTimeRoom', 'MW 10:00 AM, Room 214',
        'criteria', jsonb_build_array(
            jsonb_build_object('moments', 'Course outcomes were clear and connected to the lesson.', 'comments', '', 'rating', 'Meets Expectations'),
            jsonb_build_object('moments', 'Students participated throughout the class.', 'comments', '', 'rating', 'Meets Expectations'),
            jsonb_build_object('moments', 'Materials were prepared and supported the lesson.', 'comments', '', 'rating', 'Meets Expectations'),
            jsonb_build_object('moments', 'Questions were answered clearly.', 'comments', '', 'rating', 'Meets Expectations')
        ),
        'strengths', 'Clear course structure and student engagement.',
        'questions', '',
        'suggestions', 'Continue using varied discussion and practice activities.',
        'additionalComments', ''
    ),
    course_name,
    observed_date,
    observed_date + TIME '18:00',
    observer_id,
    observer_id
FROM observation_team
;

INSERT INTO comprehensive_review (
    review_id, source, status, payload, submitted_at,
    created_by_faculty_id, updated_by_faculty_id
) VALUES
    (1, 'form', 'submitted', '{
        "header":{"facultyName":"David Clark","date":"2026-03-01","undergoing":"Advancement","reviewerName":"Thomas Barnes"},
        "criteria":{
            "teaching":[
                {"evidence":"MATH 1050 syllabus lists outcomes, grading, and Canvas maps.","comments":"","impression":"Meets Expectations"},
                {"evidence":"Exam blueprints match published course outcomes.","comments":"","impression":"Meets Expectations"},
                {"evidence":"Inquiry labs and in-class problem sets keep students working.","comments":"","impression":"Exceeds Expectations"},
                {"evidence":"Formative comments on homework are timely.","comments":"","impression":"Meets Expectations"},
                {"evidence":"Course evaluations average 4.5/5 in face-to-face sections.","comments":"","impression":"Meets Expectations"}
            ],
            "professional-development":[
                {"evidence":"Presented department math-ed workshop in 2025.","comments":"","impression":"Meets Expectations"},
                {"evidence":"Uses course evaluations to adjust pacing.","comments":"","impression":"Meets Expectations"},
                {"evidence":"Attended a regional teaching conference.","comments":"","impression":"Meets Expectations"}
            ],
            "service":[
                {"evidence":"Serves on the department curriculum committee.","comments":"","impression":"Meets Expectations"},
                {"evidence":"Files course assessment reports on schedule.","comments":"","impression":"Meets Expectations"},
                {"evidence":"Mentors two new lecturers.","comments":"","impression":"Exceeds Expectations"},
                {"evidence":"Supports recruiting at campus visit days.","comments":"","impression":"Meets Expectations"}
            ]
        },
        "actionPlan":null
    }'::jsonb, '2026-03-01T12:00:00Z', 4, 4),
    (6, 'form', 'submitted', '{
        "header":{"facultyName":"Jane Doe","date":"2026-09-19","undergoing":"Advancement","reviewerName":"Thomas Barnes"},
        "criteria":{
            "teaching":[
                {"evidence":"ENGL 2100 course materials align with stated learning outcomes.","comments":"","impression":"Meets Expectations"},
                {"evidence":"Assignments give students regular opportunities to practice close reading and writing.","comments":"","impression":"Meets Expectations"},
                {"evidence":"Course observations describe clear explanations and active student participation.","comments":"","impression":"Exceeds Expectations"}
            ],
            "professional-development":[
                {"evidence":"Jane Doe uses student feedback to revise course activities.","comments":"","impression":"Meets Expectations"},
                {"evidence":"She participates in discipline-specific professional learning.","comments":"","impression":"Meets Expectations"}
            ],
            "service":[
                {"evidence":"She contributes to department curriculum and student support work.","comments":"","impression":"Meets Expectations"},
                {"evidence":"She supports English program assessment and planning.","comments":"","impression":"Meets Expectations"}
            ]
        },
        "actionPlan":null
    }'::jsonb, '2026-09-19T17:00:00Z', 4, 4);

INSERT INTO comprehensive_review (
    review_id, source, status, payload, submitted_at,
    created_by_faculty_id, updated_by_faculty_id
)
SELECT
    target.review_id,
    'form',
    'submitted',
    jsonb_build_object(
        'header', jsonb_build_object(
            'facultyName', target.candidate_name,
            'date', '2026-09-19',
            'undergoing', target.review_label,
            'reviewerName', target.reviewer_name
        ),
        'criteria', jsonb_build_object(
            'teaching', jsonb_build_array(
                jsonb_build_object('evidence', format('%s course materials align with stated learning outcomes.', target.candidate_name), 'comments', '', 'impression', 'Meets Expectations'),
                jsonb_build_object('evidence', 'Assignments give students regular opportunities to practice course skills.', 'comments', '', 'impression', 'Meets Expectations'),
                jsonb_build_object('evidence', 'Submitted observations describe clear explanations and active participation.', 'comments', '', 'impression', 'Exceeds Expectations')
            ),
            'professional-development', jsonb_build_array(
                jsonb_build_object('evidence', format('%s uses feedback to revise course activities.', target.candidate_name), 'comments', '', 'impression', 'Meets Expectations'),
                jsonb_build_object('evidence', 'Participates in discipline-specific professional learning.', 'comments', '', 'impression', 'Meets Expectations')
            ),
            'service', jsonb_build_array(
                jsonb_build_object('evidence', 'Contributes to department curriculum and student support work.', 'comments', '', 'impression', 'Meets Expectations'),
                jsonb_build_object('evidence', 'Supports program assessment and planning.', 'comments', '', 'impression', 'Meets Expectations')
            )
        ),
        'actionPlan', NULL
    ),
    '2026-09-19T17:00:00Z',
    target.reviewer_id,
    target.reviewer_id
FROM (VALUES
    (4, 'Sandra Foster', 'Annual', 'Thomas Barnes', 4),
    (7, 'Jane Hales', 'Advancement', 'Robert Grant', 6),
    (8, 'John Doe', 'Tenure', 'Thomas Barnes', 4)
) AS target(review_id, candidate_name, review_label, reviewer_name, reviewer_id);

-- FET lead and members acknowledged submitted Form D reviews.
UPDATE fac_review
SET form_d_ack_status = TRUE,
    form_d_ack_at = '2026-09-19T18:00:00Z',
    comprehensive_prepared_at = COALESCE(comprehensive_prepared_at, '2026-09-19T17:00:00Z')
WHERE review_id IN (
    SELECT review_id FROM comprehensive_review
    WHERE status = 'submitted' AND kind = 'group'
  )
  AND role_id IN (4, 5);

INSERT INTO response (content, is_submitted, created_by_faculty_id, updated_by_faculty_id) VALUES
    (convert_to('I appreciate the FET committee''s thorough review. I agree with the observation that my debrief segments could be lengthened. I will incorporate this feedback into future course sections.', 'UTF8'), TRUE,  2, 2),
    (convert_to('I have reviewed the Faculty Evaluation Team letter for David Clark. The recommendation is consistent with the dossier and the classroom observations on file.', 'UTF8'), TRUE,  102, 102),
    (convert_to('I support the evaluation team recommendation. The packet is complete and ready for the next stage.', 'UTF8'), TRUE,  104, 104),
    (convert_to('I have reviewed the FET recommendation and appreciate the committee''s feedback. I will use the suggestions to strengthen my teaching and service.', 'UTF8'), TRUE, 12, 12),
    (convert_to('Thank you for the FET review. I have read the recommendation and will incorporate its feedback into my upcoming courses.', 'UTF8'), TRUE, 32, 32),
    (convert_to('I have reviewed the FET recommendation and appreciate the committee''s assessment of my work. I am ready for the next stage.', 'UTF8'), TRUE, 11, 11),
    (convert_to('Thank you for the committee''s careful review. I have read the recommendation and will consider its feedback in my teaching.', 'UTF8'), TRUE, 7, 7);

INSERT INTO doc_review (doc_id, review_id, response_id, created_by_faculty_id, updated_by_faculty_id) VALUES
    (1,  1, NULL, 2, 2),
    (2,  1, NULL, 2, 2),
    (3,  1, NULL, 2, 2),
    (4,  1, NULL, 2, 2),
    (NULL, 1, 1,  2, 2),
    (28, 1, 1,    2, 2),
    (27, 1, NULL, 4, 4),
    (7,  2, NULL, 3, 3),
    (8,  2, NULL, 3, 3),
    (9,  3, NULL, 5, 5),
    (11, 5, NULL, 9, 9),
    (12, 5, NULL, 9, 9),
    (14, 5, NULL, 9, 9);

-- Link each seeded FET recommendation letter to its review.
INSERT INTO doc_review (doc_id, review_id, created_by_faculty_id, updated_by_faculty_id)
SELECT letter_doc.id, review.id, letter_doc.created_by_faculty_id, letter_doc.updated_by_faculty_id
FROM doc letter_doc
JOIN dossier_category category ON category.id = letter_doc.category_id AND category.sort_order = 10
JOIN dossier ON dossier.faculty_id = letter_doc.faculty_id
JOIN review ON review.dossier_id = dossier.id
WHERE letter_doc.faculty_id IN (7, 11, 12, 32)
  AND letter_doc.is_sample = FALSE;

-- Link candidate responses to their reviews without attaching a separate response file.
INSERT INTO doc_review (doc_id, review_id, response_id, created_by_faculty_id, updated_by_faculty_id)
SELECT NULL, review.id, response.id, candidate.id, candidate.id
FROM review
JOIN dossier ON dossier.id = review.dossier_id
JOIN faculty candidate ON candidate.id = dossier.faculty_id
JOIN response ON response.created_by_faculty_id = candidate.id AND response.is_submitted
WHERE (candidate.first_name, candidate.last_name) IN (
    ('Jane', 'Doe'), ('Jane', 'Hales'), ('John', 'Doe'), ('Sandra', 'Foster')
)
  AND NOT EXISTS (
      SELECT 1
      FROM doc_review existing
      WHERE existing.review_id = review.id
        AND existing.response_id = response.id
  );

-- Add submitted FET letter responses from Jane Doe's division dean and department chair.
WITH jane_review AS (
    SELECT review.id
    FROM review
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty candidate ON candidate.id = dossier.faculty_id
    WHERE candidate.first_name = 'Jane' AND candidate.last_name = 'Doe'
), reviewers AS (
    SELECT dean.id AS faculty_id, 'division_dean' AS role_name
    FROM faculty dean
    JOIN faculty_office office ON office.faculty_id = dean.id
      AND office.office = 'division_dean'
      AND office.ended_on IS NULL
    WHERE office.division = 'Seed'
    UNION ALL
    SELECT chair.id AS faculty_id, 'department_chair' AS role_name
    FROM faculty chair
    JOIN faculty_office office ON office.faculty_id = chair.id
      AND office.office = 'department_chair'
      AND office.ended_on IS NULL
    WHERE office.department = 'English'
), new_responses AS (
    INSERT INTO response (content, is_submitted, created_by_faculty_id, updated_by_faculty_id)
    SELECT
        CASE reviewers.role_name
            WHEN 'division_dean' THEN convert_to('I reviewed Jane Doe''s FET recommendation and support moving the review forward to A&T.', 'UTF8')
            ELSE convert_to('I reviewed Jane Doe''s FET recommendation and confirm the department has completed its review.', 'UTF8')
        END,
        TRUE,
        reviewers.faculty_id,
        reviewers.faculty_id
    FROM reviewers
    WHERE NOT EXISTS (
        SELECT 1
        FROM jane_review
        JOIN doc_review ON doc_review.review_id = jane_review.id
        JOIN response existing_response ON existing_response.id = doc_review.response_id
        WHERE existing_response.created_by_faculty_id = reviewers.faculty_id
          AND existing_response.is_submitted
    )
    RETURNING id, created_by_faculty_id
)
INSERT INTO doc_review (doc_id, review_id, response_id, created_by_faculty_id, updated_by_faculty_id)
SELECT NULL, jane_review.id, new_responses.id,
       new_responses.created_by_faculty_id, new_responses.created_by_faculty_id
FROM new_responses
CROSS JOIN jane_review;

-- Add dean and department chair responses for Jane Hales, John Doe, and Sandra Foster.
WITH targets AS (
    SELECT review.id AS review_id,
           candidate.first_name || ' ' || candidate.last_name AS candidate_name,
           candidate.department,
           candidate.division
    FROM review
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty candidate ON candidate.id = dossier.faculty_id
    WHERE (candidate.first_name, candidate.last_name) IN (
        ('Jane', 'Hales'), ('John', 'Doe'), ('Sandra', 'Foster')
    )
), reviewers AS (
    SELECT targets.review_id, targets.candidate_name, dean.id AS faculty_id,
           'division_dean' AS role_name
    FROM targets
    JOIN faculty_office dean_office ON dean_office.office = 'division_dean'
      AND dean_office.ended_on IS NULL
      AND dean_office.division = targets.division
    JOIN faculty dean ON dean.id = dean_office.faculty_id
    UNION ALL
    SELECT targets.review_id, targets.candidate_name, chair.id AS faculty_id,
           'department_chair' AS role_name
    FROM targets
    JOIN faculty_office chair_office ON chair_office.office = 'department_chair'
      AND chair_office.ended_on IS NULL
      AND chair_office.department = targets.department
    JOIN faculty chair ON chair.id = chair_office.faculty_id
), new_responses AS (
    INSERT INTO response (content, is_submitted, created_by_faculty_id, updated_by_faculty_id)
    SELECT
        CASE reviewers.role_name
            WHEN 'division_dean' THEN convert_to(format('I reviewed the FET recommendation for %s (review %s) and support moving the review forward.', reviewers.candidate_name, reviewers.review_id), 'UTF8')
            ELSE convert_to(format('I reviewed the FET recommendation for %s (review %s) and confirm the department review is complete.', reviewers.candidate_name, reviewers.review_id), 'UTF8')
        END,
        TRUE,
        reviewers.faculty_id,
        reviewers.faculty_id
    FROM reviewers
    WHERE NOT EXISTS (
        SELECT 1
        FROM doc_review
        JOIN response existing ON existing.id = doc_review.response_id
        WHERE doc_review.review_id = reviewers.review_id
          AND existing.created_by_faculty_id = reviewers.faculty_id
          AND existing.is_submitted
    )
    RETURNING id, created_by_faculty_id, content
)
INSERT INTO doc_review (doc_id, review_id, response_id, created_by_faculty_id, updated_by_faculty_id)
SELECT NULL, reviewers.review_id, new_responses.id,
       new_responses.created_by_faculty_id, new_responses.created_by_faculty_id
FROM new_responses
JOIN reviewers ON reviewers.faculty_id = new_responses.created_by_faculty_id
    AND convert_from(new_responses.content, 'UTF8') LIKE format('%%(review %s)%%', reviewers.review_id);

UPDATE review
SET lor_sent_at = '2026-09-20T18:00:00Z',
    lor_sent_candidate = TRUE,
    lor_sent_chair = TRUE,
    lor_sent_dean = TRUE
WHERE id IN (4, 6, 7, 8);

UPDATE review
SET lor_sent_at = '2026-09-18T18:00:00Z',
    lor_sent_candidate = TRUE,
    lor_sent_chair = TRUE,
    lor_sent_dean = TRUE
WHERE id = 1;

INSERT INTO audit_logs (
    staff_id,
    faculty_id,
    role_id,
    person_name,
    action,
    table_name,
    row_id,
    summary,
    is_unusual
) VALUES
    (5,    NULL, 6,    'Diane Crawford',   'view', 'review',     1,    'Diane Crawford viewed review 1 (Clark advancement).', FALSE),
    (4,    NULL, 8,    'Leo Griffith',     'view', 'dossier',    1,    'Leo Griffith viewed dossier 1 (Clark advancement).', FALSE),
    (NULL, 103,  3,    'Brian Olson',      'view', 'review',     1,    'Brian Olson viewed FET roster and stage for review 1.', FALSE),
    (NULL, 101,  2,    'Nathan Reeves',    'view', 'doc',        8,    'Nathan Reeves viewed Comprehensive Review Form D for review 2 (Parker annual).', FALSE),
    (4,    NULL, 8,    'Leo Griffith',     'view', 'audit_logs', NULL, 'Leo Griffith viewed audit logs for date range 2026-08-01 to 2026-11-30.', FALSE),
    (NULL, 2,    1,    'David Clark',      'view', 'dossier',    1,    'David Clark viewed own dossier and FET review timeline for review 1.', FALSE),
    (NULL, 3,    1,    'Laura Parker',     'view', 'doc',        7,    'Laura Parker viewed own self-evaluation document for review 2.', FALSE),
    (NULL, 9,    1,    'Patricia Warren',  'add',  'doc',        14,   'Patricia Warren submitted letter of application for review 5.', FALSE),
    (2,    NULL, 10,   'Susan Mercer',     'edit', 'review',     1,    'Susan Mercer marked provost_forward on review 1.', FALSE),
    (1,    NULL, 9,    'Richard Holloway', 'view', 'review',     4,    'Richard Holloway viewed packet for review 4 (Foster annual).', FALSE),
    (NULL, NULL, NULL, 'Unknown',          'view', 'dossier',    1,    'Unknown session tried to view dossier 1 without access.', TRUE);

-- One finished tenure review in 2020, and one open advancement review in 2026.
WITH past_faculty AS (
    SELECT id
    FROM faculty
    WHERE email IN (
        'margaret.holt@college.edu',
        'joseph.christensen@college.edu',
        'john.olsen@college.edu',
        'heber.jensen@college.edu',
        'daniel.lund@college.edu',
        'john.call@college.edu',
        'benjamin.bingham@college.edu',
        'hannah.marriott@college.edu',
        'jane.nielson@college.edu',
        'emily.snow@college.edu'
    )
), past_dossiers AS (
    INSERT INTO dossier (faculty_id, created_date, submitted_at)
    SELECT id, DATE '2020-08-25', TIMESTAMPTZ '2020-09-01 12:00:00+00'
    FROM past_faculty
    RETURNING id, faculty_id
), past_reviews AS (
    INSERT INTO review (
        type_id,
        dossier_id,
        pres_approve,
        provost_forward,
        bot_approve,
        at_forward,
        fet_forward,
        fet_forward_changed_at,
        date_started,
        date_due,
        lor_sent_at,
        lor_sent_candidate,
        lor_sent_chair,
        lor_sent_dean,
        created_by_faculty_id,
        updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM review_type WHERE type = 'tenure'),
        past_dossiers.id,
        TRUE,
        TRUE,
        TRUE,
        TRUE,
        TRUE,
        TIMESTAMPTZ '2020-10-20 18:00:00+00',
        DATE '2020-09-08',
        DATE '2021-05-09',
        TIMESTAMPTZ '2020-10-15 18:00:00+00',
        TRUE,
        TRUE,
        TRUE,
        past_dossiers.faculty_id,
        past_dossiers.faculty_id
    FROM past_dossiers
    RETURNING id, created_by_faculty_id
), past_responses AS (
    INSERT INTO response (content, is_submitted, created_by_faculty_id, updated_by_faculty_id)
    SELECT
        convert_to('I received the Faculty Evaluation Team letter and submitted my response.', 'UTF8'),
        TRUE,
        past_reviews.created_by_faculty_id,
        past_reviews.created_by_faculty_id
    FROM past_reviews
    RETURNING id, created_by_faculty_id
), past_links AS (
    INSERT INTO doc_review (doc_id, review_id, response_id, created_by_faculty_id, updated_by_faculty_id)
    SELECT
        NULL,
        past_reviews.id,
        past_responses.id,
        past_responses.created_by_faculty_id,
        past_responses.created_by_faculty_id
    FROM past_responses
    JOIN past_reviews ON past_reviews.created_by_faculty_id = past_responses.created_by_faculty_id
    RETURNING review_id
), current_dossiers AS (
    INSERT INTO dossier (faculty_id, created_date, submitted_at)
    SELECT id, DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'
    FROM past_faculty
    RETURNING id, faculty_id
), current_reviews AS (
    INSERT INTO review (
        type_id,
        dossier_id,
        pres_approve,
        provost_forward,
        bot_approve,
        at_forward,
        fet_forward,
        date_started,
        date_due,
        created_by_faculty_id,
        updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM review_type WHERE type = 'advancement'),
        current_dossiers.id,
        FALSE,
        FALSE,
        FALSE,
        FALSE,
        FALSE,
        DATE '2026-09-08',
        DATE '2027-05-09',
        current_dossiers.faculty_id,
        current_dossiers.faculty_id
    FROM current_dossiers
    RETURNING id, dossier_id
), assignments (candidate_email, cycle, lead_email, member_email) AS (
    VALUES
        -- Each FET team: one lead + at least two members (one row per member).
        ('margaret.holt@college.edu', 'past', 'thomas.barnes@college.edu', 'james.wheeler@college.edu'),
        ('margaret.holt@college.edu', 'past', 'thomas.barnes@college.edu', 'edward.stone@college.edu'),
        ('margaret.holt@college.edu', 'current', 'john.erickson@college.edu', 'john.stoddard@college.edu'),
        ('margaret.holt@college.edu', 'current', 'john.erickson@college.edu', 'james.wheeler@college.edu'),
        ('joseph.christensen@college.edu', 'past', 'james.wheeler@college.edu', 'john.stoddard@college.edu'),
        ('joseph.christensen@college.edu', 'past', 'james.wheeler@college.edu', 'thomas.barnes@college.edu'),
        ('joseph.christensen@college.edu', 'current', 'john.thatcher@college.edu', 'john.grow@college.edu'),
        ('joseph.christensen@college.edu', 'current', 'john.thatcher@college.edu', 'john.pratt@college.edu'),
        ('john.olsen@college.edu', 'past', 'edward.stone@college.edu', 'sarah.westwood@college.edu'),
        ('john.olsen@college.edu', 'past', 'edward.stone@college.edu', 'james.wheeler@college.edu'),
        ('john.olsen@college.edu', 'current', 'margaret.woolley@college.edu', 'charles.leavitt@college.edu'),
        ('john.olsen@college.edu', 'current', 'margaret.woolley@college.edu', 'thomas.barnes@college.edu'),
        ('heber.jensen@college.edu', 'past', 'william.iverson@college.edu', 'jane.despain@college.edu'),
        ('heber.jensen@college.edu', 'past', 'william.iverson@college.edu', 'jane.naylor@college.edu'),
        ('heber.jensen@college.edu', 'current', 'john.pratt@college.edu', 'jane.naylor@college.edu'),
        ('heber.jensen@college.edu', 'current', 'john.pratt@college.edu', 'john.grow@college.edu'),
        ('daniel.lund@college.edu', 'past', 'thomas.barnes@college.edu', 'jane.naylor@college.edu'),
        ('daniel.lund@college.edu', 'past', 'thomas.barnes@college.edu', 'james.wheeler@college.edu'),
        ('daniel.lund@college.edu', 'current', 'jane.ballard@college.edu', 'jane.draper@college.edu'),
        ('daniel.lund@college.edu', 'current', 'jane.ballard@college.edu', 'john.grow@college.edu'),
        ('john.call@college.edu', 'past', 'james.wheeler@college.edu', 'john.pratt@college.edu'),
        ('john.call@college.edu', 'past', 'james.wheeler@college.edu', 'edward.stone@college.edu'),
        ('john.call@college.edu', 'current', 'eliza.peay@college.edu', 'isaac.hatch@college.edu'),
        ('john.call@college.edu', 'current', 'eliza.peay@college.edu', 'edward.stone@college.edu'),
        ('benjamin.bingham@college.edu', 'past', 'robert.grant@college.edu', 'john.thatcher@college.edu'),
        ('benjamin.bingham@college.edu', 'past', 'robert.grant@college.edu', 'john.pratt@college.edu'),
        ('benjamin.bingham@college.edu', 'current', 'john.phelps@college.edu', 'jane.romney@college.edu'),
        ('benjamin.bingham@college.edu', 'current', 'john.phelps@college.edu', 'john.thatcher@college.edu'),
        ('hannah.marriott@college.edu', 'past', 'edward.stone@college.edu', 'eliza.peay@college.edu'),
        ('hannah.marriott@college.edu', 'past', 'edward.stone@college.edu', 'james.wheeler@college.edu'),
        ('hannah.marriott@college.edu', 'current', 'sarah.westwood@college.edu', 'emma.cutler@college.edu'),
        ('hannah.marriott@college.edu', 'current', 'sarah.westwood@college.edu', 'john.stoddard@college.edu'),
        ('jane.nielson@college.edu', 'past', 'sarah.westwood@college.edu', 'john.grow@college.edu'),
        ('jane.nielson@college.edu', 'past', 'sarah.westwood@college.edu', 'jane.despain@college.edu'),
        ('jane.nielson@college.edu', 'current', 'jane.despain@college.edu', 'jane.ashby@college.edu'),
        ('jane.nielson@college.edu', 'current', 'jane.despain@college.edu', 'john.grow@college.edu'),
        ('emily.snow@college.edu', 'past', 'william.iverson@college.edu', 'charles.leavitt@college.edu'),
        ('emily.snow@college.edu', 'past', 'william.iverson@college.edu', 'jane.naylor@college.edu'),
        ('emily.snow@college.edu', 'current', 'n.reeves@college.edu', 'david.archer@college.edu'),
        ('emily.snow@college.edu', 'current', 'n.reeves@college.edu', 'edward.stone@college.edu')
), review_teams AS (
    SELECT past_reviews.id AS review_id, past_dossiers.faculty_id, 'past' AS cycle
    FROM past_reviews
    JOIN past_dossiers ON past_dossiers.faculty_id = past_reviews.created_by_faculty_id
    UNION ALL
    SELECT current_reviews.id, current_dossiers.faculty_id, 'current'
    FROM current_reviews
    JOIN current_dossiers ON current_dossiers.id = current_reviews.dossier_id
)
INSERT INTO fac_review (fac_id, role_id, review_id)
SELECT review_teams.faculty_id, candidate_role.id, review_teams.review_id
FROM review_teams
JOIN role candidate_role ON candidate_role.name = 'faculty_member'
WHERE EXISTS (SELECT 1 FROM past_links)
UNION ALL
SELECT DISTINCT lead.id, lead_role.id, review_teams.review_id
FROM review_teams
JOIN faculty candidate ON candidate.id = review_teams.faculty_id
JOIN assignments ON assignments.candidate_email = candidate.email AND assignments.cycle = review_teams.cycle
JOIN faculty lead ON lead.email = assignments.lead_email
JOIN role lead_role ON lead_role.name = 'fet_lead'
UNION ALL
SELECT member.id, member_role.id, review_teams.review_id
FROM review_teams
JOIN faculty candidate ON candidate.id = review_teams.faculty_id
JOIN assignments ON assignments.candidate_email = candidate.email AND assignments.cycle = review_teams.cycle
JOIN faculty member ON member.email = assignments.member_email
JOIN role member_role ON member_role.name = 'fet_member';

-- Annual reviews in the years between the 2020 tenure review and the 2026 advancement review.
WITH past_and_pres AS (
    SELECT faculty.id AS faculty_id, past_dossier.id AS dossier_id
    FROM faculty
    JOIN dossier past_dossier
        ON past_dossier.faculty_id = faculty.id
        AND past_dossier.created_date = DATE '2020-08-25'
    WHERE faculty.email IN (
        'margaret.holt@college.edu',
        'joseph.christensen@college.edu',
        'john.olsen@college.edu',
        'heber.jensen@college.edu',
        'daniel.lund@college.edu',
        'john.call@college.edu',
        'benjamin.bingham@college.edu',
        'hannah.marriott@college.edu',
        'jane.nielson@college.edu',
        'emily.snow@college.edu'
    )
), review_years (date_started, date_due) AS (
    VALUES
        (DATE '2021-09-08', DATE '2022-04-15'),
        (DATE '2022-09-08', DATE '2023-04-15'),
        (DATE '2023-09-08', DATE '2024-04-15'),
        (DATE '2024-09-08', DATE '2025-04-15'),
        (DATE '2025-09-08', DATE '2026-04-15')
), new_reviews AS (
    INSERT INTO review (
        type_id,
        dossier_id,
        pres_approve,
        provost_forward,
        bot_approve,
        at_forward,
        fet_forward,
        date_started,
        date_due,
        created_by_faculty_id,
        updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM review_type WHERE type = 'annual'),
        past_and_pres.dossier_id,
        TRUE,
        TRUE,
        FALSE,
        FALSE,
        FALSE,
        review_years.date_started,
        review_years.date_due,
        past_and_pres.faculty_id,
        past_and_pres.faculty_id
    FROM past_and_pres
    CROSS JOIN review_years
    RETURNING id, created_by_faculty_id
)
INSERT INTO fac_review (fac_id, role_id, review_id)
SELECT new_reviews.created_by_faculty_id, role.id, new_reviews.id
FROM new_reviews
JOIN role ON role.name = 'faculty_member';

-- Five faculty have a finished 2020 tenure review and no review this year.
WITH past_only AS (
    SELECT id
    FROM faculty
    WHERE email IN (
        'john.farnsworth@college.edu',
        'isaac.hatch@college.edu',
        'jane.romney@college.edu',
        'emma.cutler@college.edu',
        'jane.ashby@college.edu'
    )
), past_only_dossiers AS (
    INSERT INTO dossier (faculty_id, created_date, submitted_at)
    SELECT id, DATE '2020-08-25', TIMESTAMPTZ '2020-09-01 12:00:00+00'
    FROM past_only
    RETURNING id, faculty_id
), past_only_reviews AS (
    INSERT INTO review (
        type_id,
        dossier_id,
        pres_approve,
        provost_forward,
        bot_approve,
        at_forward,
        fet_forward,
        fet_forward_changed_at,
        date_started,
        date_due,
        lor_sent_at,
        lor_sent_candidate,
        lor_sent_chair,
        lor_sent_dean,
        created_by_faculty_id,
        updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM review_type WHERE type = 'tenure'),
        past_only_dossiers.id,
        TRUE,
        TRUE,
        TRUE,
        TRUE,
        TRUE,
        TIMESTAMPTZ '2020-10-20 18:00:00+00',
        DATE '2020-09-08',
        DATE '2021-05-09',
        TIMESTAMPTZ '2020-10-15 18:00:00+00',
        TRUE,
        TRUE,
        TRUE,
        past_only_dossiers.faculty_id,
        past_only_dossiers.faculty_id
    FROM past_only_dossiers
    RETURNING id, created_by_faculty_id
), past_only_responses AS (
    INSERT INTO response (content, is_submitted, created_by_faculty_id, updated_by_faculty_id)
    SELECT
        convert_to('I received the Faculty Evaluation Team letter and submitted my response.', 'UTF8'),
        TRUE,
        past_only_reviews.created_by_faculty_id,
        past_only_reviews.created_by_faculty_id
    FROM past_only_reviews
    RETURNING id, created_by_faculty_id
), past_only_links AS (
    INSERT INTO doc_review (doc_id, review_id, response_id, created_by_faculty_id, updated_by_faculty_id)
    SELECT
        NULL,
        past_only_reviews.id,
        past_only_responses.id,
        past_only_responses.created_by_faculty_id,
        past_only_responses.created_by_faculty_id
    FROM past_only_responses
    JOIN past_only_reviews ON past_only_reviews.created_by_faculty_id = past_only_responses.created_by_faculty_id
    RETURNING review_id
)
INSERT INTO fac_review (fac_id, role_id, review_id)
SELECT past_only_dossiers.faculty_id, candidate_role.id, past_only_reviews.id
FROM past_only_reviews
JOIN past_only_dossiers ON past_only_dossiers.faculty_id = past_only_reviews.created_by_faculty_id
JOIN role candidate_role ON candidate_role.name = 'faculty_member'
WHERE EXISTS (SELECT 1 FROM past_only_links)
UNION ALL
SELECT DISTINCT lead.id, lead_role.id, past_only_reviews.id
FROM past_only_reviews
JOIN faculty candidate ON candidate.id = past_only_reviews.created_by_faculty_id
JOIN (
    VALUES
        ('john.farnsworth@college.edu', 'thomas.barnes@college.edu', 'john.pratt@college.edu'),
        ('john.farnsworth@college.edu', 'thomas.barnes@college.edu', 'edward.stone@college.edu'),
        ('isaac.hatch@college.edu', 'james.wheeler@college.edu', 'john.thatcher@college.edu'),
        ('isaac.hatch@college.edu', 'james.wheeler@college.edu', 'john.pratt@college.edu'),
        ('jane.romney@college.edu', 'robert.grant@college.edu', 'eliza.peay@college.edu'),
        ('jane.romney@college.edu', 'robert.grant@college.edu', 'john.thatcher@college.edu'),
        ('emma.cutler@college.edu', 'edward.stone@college.edu', 'john.phelps@college.edu'),
        ('emma.cutler@college.edu', 'edward.stone@college.edu', 'james.wheeler@college.edu'),
        ('jane.ashby@college.edu', 'sarah.westwood@college.edu', 'john.grow@college.edu'),
        ('jane.ashby@college.edu', 'sarah.westwood@college.edu', 'jane.despain@college.edu')
) AS assignment (candidate_email, lead_email, member_email) ON assignment.candidate_email = candidate.email
JOIN faculty lead ON lead.email = assignment.lead_email
JOIN role lead_role ON lead_role.name = 'fet_lead'
UNION ALL
SELECT member.id, member_role.id, past_only_reviews.id
FROM past_only_reviews
JOIN faculty candidate ON candidate.id = past_only_reviews.created_by_faculty_id
JOIN (
    VALUES
        ('john.farnsworth@college.edu', 'thomas.barnes@college.edu', 'john.pratt@college.edu'),
        ('john.farnsworth@college.edu', 'thomas.barnes@college.edu', 'edward.stone@college.edu'),
        ('isaac.hatch@college.edu', 'james.wheeler@college.edu', 'john.thatcher@college.edu'),
        ('isaac.hatch@college.edu', 'james.wheeler@college.edu', 'john.pratt@college.edu'),
        ('jane.romney@college.edu', 'robert.grant@college.edu', 'eliza.peay@college.edu'),
        ('jane.romney@college.edu', 'robert.grant@college.edu', 'john.thatcher@college.edu'),
        ('emma.cutler@college.edu', 'edward.stone@college.edu', 'john.phelps@college.edu'),
        ('emma.cutler@college.edu', 'edward.stone@college.edu', 'james.wheeler@college.edu'),
        ('jane.ashby@college.edu', 'sarah.westwood@college.edu', 'john.grow@college.edu'),
        ('jane.ashby@college.edu', 'sarah.westwood@college.edu', 'jane.despain@college.edu')
) AS assignment (candidate_email, lead_email, member_email) ON assignment.candidate_email = candidate.email
JOIN faculty member ON member.email = assignment.member_email
JOIN role member_role ON member_role.name = 'fet_member';

-- The 2020 tenure reviews are finished, so each one has observations, Form D, and a signed letter.
WITH past_tenure AS (
    SELECT DISTINCT ON (review.id)
        review.id AS review_id,
        dossier.faculty_id,
        TRIM(faculty.first_name || ' ' || faculty.last_name) AS candidate_name,
        lead_review.id AS lead_fac_review_id,
        lead.id AS lead_id,
        TRIM(lead.first_name || ' ' || lead.last_name) AS lead_name
    FROM review
    JOIN review_type ON review_type.id = review.type_id AND review_type.type = 'tenure'
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty ON faculty.id = dossier.faculty_id
    JOIN fac_review lead_review ON lead_review.review_id = review.id
    JOIN role lead_role ON lead_role.id = lead_review.role_id AND lead_role.name = 'fet_lead'
    JOIN faculty lead ON lead.id = lead_review.fac_id
    WHERE review.date_started = DATE '2020-09-08'
      AND faculty.email IN (
          'margaret.holt@college.edu',
          'joseph.christensen@college.edu',
          'john.olsen@college.edu',
          'heber.jensen@college.edu',
          'daniel.lund@college.edu',
          'john.call@college.edu',
          'benjamin.bingham@college.edu',
          'hannah.marriott@college.edu',
          'jane.nielson@college.edu',
          'emily.snow@college.edu',
          'john.farnsworth@college.edu',
          'isaac.hatch@college.edu',
          'jane.romney@college.edu',
          'emma.cutler@college.edu',
          'jane.ashby@college.edu'
      )
    ORDER BY review.id
), past_tenure_members AS (
    SELECT
        past_tenure.review_id,
        member_review.id AS member_fac_review_id,
        member.id AS member_id
    FROM past_tenure
    JOIN fac_review member_review ON member_review.review_id = past_tenure.review_id
    JOIN role member_role ON member_role.id = member_review.role_id AND member_role.name = 'fet_member'
    JOIN faculty member ON member.id = member_review.fac_id
), observers AS (
    SELECT review_id, candidate_name, lead_fac_review_id AS fac_review_id, lead_id AS faculty_id, DATE '2020-09-20' AS observed_on
    FROM past_tenure
    UNION ALL
    SELECT
        past_tenure.review_id,
        past_tenure.candidate_name,
        past_tenure_members.member_fac_review_id,
        past_tenure_members.member_id,
        DATE '2020-09-22'
    FROM past_tenure_members
    JOIN past_tenure ON past_tenure.review_id = past_tenure_members.review_id
), new_observations AS (
    INSERT INTO course_observation (
        content, fac_review_id, source, status, payload, course_observed, observed_on,
        submitted_at, created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        'Submitted classroom observation for ' || candidate_name || '.',
        fac_review_id,
        'form',
        'submitted',
        jsonb_build_object(
            'formType', 'c1',
            'facultyName', candidate_name,
            'courseObserved', 'Course observation',
            'date', observed_on::TEXT,
            'numberOfStudents', '24',
            'dayTimeRoom', 'MW 10:00 AM, Room 214',
            'criteria', jsonb_build_array(
                jsonb_build_object('moments', 'Course outcomes were clear and connected to the lesson.', 'comments', '', 'rating', 'Meets Expectations'),
                jsonb_build_object('moments', 'Students participated throughout the class.', 'comments', '', 'rating', 'Meets Expectations'),
                jsonb_build_object('moments', 'Materials were prepared and supported the lesson.', 'comments', '', 'rating', 'Meets Expectations'),
                jsonb_build_object('moments', 'Questions were answered clearly.', 'comments', '', 'rating', 'Meets Expectations')
            ),
            'strengths', 'Clear course structure and student engagement.',
            'questions', '',
            'suggestions', 'Continue using varied discussion and practice activities.',
            'additionalComments', ''
        ),
        'Course observation',
        observed_on,
        observed_on + TIME '18:00',
        faculty_id,
        faculty_id
    FROM observers
    RETURNING id
), new_forms AS (
    INSERT INTO comprehensive_review (
        review_id, source, status, payload, submitted_at,
        created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        past_tenure.review_id,
        'form',
        'submitted',
        jsonb_build_object(
            'header', jsonb_build_object(
                'facultyName', past_tenure.candidate_name,
                'date', '2020-10-01',
                'undergoing', 'Tenure',
                'reviewerName', past_tenure.lead_name
            ),
            'criteria', jsonb_build_object(
                'teaching', jsonb_build_array(
                    jsonb_build_object('evidence', past_tenure.candidate_name || ' course materials align with stated learning outcomes.', 'comments', '', 'impression', 'Meets Expectations'),
                    jsonb_build_object('evidence', 'Assignments give students regular opportunities to practice course skills.', 'comments', '', 'impression', 'Meets Expectations'),
                    jsonb_build_object('evidence', 'Submitted observations describe clear explanations and active participation.', 'comments', '', 'impression', 'Exceeds Expectations')
                ),
                'professional-development', jsonb_build_array(
                    jsonb_build_object('evidence', past_tenure.candidate_name || ' uses feedback to revise course activities.', 'comments', '', 'impression', 'Meets Expectations'),
                    jsonb_build_object('evidence', 'Participates in discipline-specific professional learning.', 'comments', '', 'impression', 'Meets Expectations')
                ),
                'service', jsonb_build_array(
                    jsonb_build_object('evidence', 'Contributes to department curriculum and student support work.', 'comments', '', 'impression', 'Meets Expectations'),
                    jsonb_build_object('evidence', 'Supports program assessment and planning.', 'comments', '', 'impression', 'Meets Expectations')
                )
            ),
            'actionPlan', NULL
        ),
        TIMESTAMPTZ '2020-10-01 17:00:00+00',
        past_tenure.lead_id,
        past_tenure.lead_id
    FROM past_tenure
    RETURNING id
), new_letters AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path, is_submitted,
        created_at, created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        (SELECT id FROM dossier_category WHERE label = 'FET recommendation letter'),
        past_tenure.faculty_id,
        LEFT(past_tenure.candidate_name || ' FET letter', 64),
        'seed-past-tenure-' || past_tenure.faculty_id || '.txt',
        TRUE,
        TIMESTAMPTZ '2020-10-10 18:00:00+00',
        past_tenure.lead_id,
        past_tenure.lead_id
    FROM past_tenure
    RETURNING id, faculty_id, created_by_faculty_id
), letter_links AS (
    INSERT INTO doc_review (doc_id, review_id, created_by_faculty_id, updated_by_faculty_id)
    SELECT new_letters.id, past_tenure.review_id, new_letters.created_by_faculty_id, new_letters.created_by_faculty_id
    FROM new_letters
    JOIN past_tenure ON past_tenure.faculty_id = new_letters.faculty_id
    RETURNING id
)
UPDATE fac_review
SET lor_approval_status = TRUE,
    lor_approval_decided_at = TIMESTAMPTZ '2020-10-12 18:00:00+00',
    form_d_ack_status = TRUE,
    form_d_ack_at = TIMESTAMPTZ '2020-10-12 18:00:00+00',
    comprehensive_prepared_at = TIMESTAMPTZ '2020-10-10 18:00:00+00'
WHERE id IN (
    SELECT lead_fac_review_id FROM past_tenure
    UNION
    SELECT member_fac_review_id FROM past_tenure_members
)
  AND EXISTS (SELECT 1 FROM new_observations)
  AND EXISTS (SELECT 1 FROM new_forms)
  AND EXISTS (SELECT 1 FROM letter_links);

UPDATE review
SET fet_forward_changed_at = TIMESTAMPTZ '2020-10-20 18:00:00+00',
    at_changed_at = TIMESTAMPTZ '2020-11-01 18:00:00+00',
    provost_changed_at = TIMESTAMPTZ '2020-11-15 18:00:00+00',
    pres_changed_at = TIMESTAMPTZ '2020-12-01 18:00:00+00',
    bot_changed_at = TIMESTAMPTZ '2021-01-15 18:00:00+00'
WHERE date_started = DATE '2020-09-08'
  AND type_id = (SELECT id FROM review_type WHERE type = 'tenure')
  AND dossier_id IN (
      SELECT dossier.id
      FROM dossier
      JOIN faculty ON faculty.id = dossier.faculty_id
      WHERE faculty.email IN (
          'margaret.holt@college.edu',
          'joseph.christensen@college.edu',
          'john.olsen@college.edu',
          'heber.jensen@college.edu',
          'daniel.lund@college.edu',
          'john.call@college.edu',
          'benjamin.bingham@college.edu',
          'hannah.marriott@college.edu',
          'jane.nielson@college.edu',
          'emily.snow@college.edu',
          'john.farnsworth@college.edu',
          'isaac.hatch@college.edu',
          'jane.romney@college.edu',
          'emma.cutler@college.edu',
          'jane.ashby@college.edu'
      )
  );

WITH past_tenure AS (
    SELECT
        review.id AS review_id,
        TRIM(faculty.first_name || ' ' || faculty.last_name) AS candidate_name,
        faculty.department,
        faculty.division
    FROM review
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty ON faculty.id = dossier.faculty_id
    JOIN review_type ON review_type.id = review.type_id AND review_type.type = 'tenure'
    WHERE review.date_started = DATE '2020-09-08'
      AND faculty.email IN (
          'margaret.holt@college.edu',
          'joseph.christensen@college.edu',
          'john.olsen@college.edu',
          'heber.jensen@college.edu',
          'daniel.lund@college.edu',
          'john.call@college.edu',
          'benjamin.bingham@college.edu',
          'hannah.marriott@college.edu',
          'jane.nielson@college.edu',
          'emily.snow@college.edu',
          'john.farnsworth@college.edu',
          'isaac.hatch@college.edu',
          'jane.romney@college.edu',
          'emma.cutler@college.edu',
          'jane.ashby@college.edu'
      )
), reviewers AS (
    SELECT past_tenure.review_id, past_tenure.candidate_name, dean.id AS faculty_id, 'division_dean' AS role_name
    FROM past_tenure
    JOIN faculty_office dean_office ON dean_office.office = 'division_dean'
      AND dean_office.ended_on IS NULL
      AND dean_office.division = past_tenure.division
    JOIN faculty dean ON dean.id = dean_office.faculty_id
    UNION ALL
    SELECT past_tenure.review_id, past_tenure.candidate_name, chair.id, 'department_chair'
    FROM past_tenure
    JOIN faculty_office chair_office ON chair_office.office = 'department_chair'
      AND chair_office.ended_on IS NULL
      AND chair_office.department = past_tenure.department
    JOIN faculty chair ON chair.id = chair_office.faculty_id
), new_responses AS (
    INSERT INTO response (content, is_submitted, created_by_faculty_id, updated_by_faculty_id)
    SELECT
        CASE reviewers.role_name
            WHEN 'division_dean' THEN convert_to(format('I reviewed the FET recommendation for %s (review %s) and support moving the review forward.', reviewers.candidate_name, reviewers.review_id), 'UTF8')
            ELSE convert_to(format('I reviewed the FET recommendation for %s (review %s) and confirm the department review is complete.', reviewers.candidate_name, reviewers.review_id), 'UTF8')
        END,
        TRUE,
        reviewers.faculty_id,
        reviewers.faculty_id
    FROM reviewers
    RETURNING id, content, created_by_faculty_id
)
INSERT INTO doc_review (doc_id, review_id, response_id, created_by_faculty_id, updated_by_faculty_id)
SELECT NULL, reviewers.review_id, new_responses.id, new_responses.created_by_faculty_id, new_responses.created_by_faculty_id
FROM new_responses
JOIN reviewers ON reviewers.faculty_id = new_responses.created_by_faculty_id
    AND convert_from(new_responses.content, 'UTF8') LIKE format('%%(review %s)%%', reviewers.review_id);

-- Five faculty have an open 2026 dossier and no review.
WITH no_team AS (
    SELECT id
    FROM faculty
    WHERE email IN (
        'jane.parry@college.edu',
        'richard.woodruff@college.edu',
        'abigail.farrer@college.edu',
        'leah.bringhurst@college.edu',
        'richard.bair@college.edu'
    )
), no_team_dossiers AS (
    INSERT INTO dossier (faculty_id, created_date)
    SELECT id, DATE '2026-08-25'
    FROM no_team
    RETURNING id, faculty_id
), cover_letters AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path, is_submitted,
        created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        (SELECT id FROM dossier_category WHERE label = 'Cover letter'),
        no_team.id,
        'Cover letter',
        format('seed-no-team-%s-cover.txt', no_team.id),
        TRUE,
        no_team.id,
        no_team.id
    FROM no_team
    RETURNING id, faculty_id
), vitae AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path, is_submitted,
        created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        (SELECT id FROM dossier_category WHERE label = 'Current curriculum vitae'),
        no_team.id,
        'Curriculum vitae',
        format('seed-no-team-%s-cv.txt', no_team.id),
        TRUE,
        no_team.id,
        no_team.id
    FROM no_team
    RETURNING id, faculty_id
), linked_docs AS (
    INSERT INTO dossier_doc (dossier_id, doc_id)
    SELECT no_team_dossiers.id, cover_letters.id
    FROM cover_letters
    JOIN no_team_dossiers ON no_team_dossiers.faculty_id = cover_letters.faculty_id
    UNION ALL
    SELECT no_team_dossiers.id, vitae.id
    FROM vitae
    JOIN no_team_dossiers ON no_team_dossiers.faculty_id = vitae.faculty_id
    RETURNING dossier_id
)
SELECT dossier_id FROM linked_docs;

-- Reviews with an FET team get one file in every dossier section. Annual reviews are left out.
INSERT INTO dossier_doc (dossier_id, doc_id)
SELECT DISTINCT review.dossier_id, letter.id
FROM review
JOIN review_type ON review_type.id = review.type_id AND review_type.type <> 'annual'
JOIN dossier ON dossier.id = review.dossier_id
JOIN doc letter ON letter.faculty_id = dossier.faculty_id
JOIN dossier_category letter_category ON letter_category.id = letter.category_id
    AND letter_category.label = 'FET recommendation letter'
JOIN doc_review ON doc_review.doc_id = letter.id AND doc_review.review_id = review.id
WHERE EXISTS (
    SELECT 1
    FROM fac_review
    JOIN role ON role.id = fac_review.role_id
    WHERE fac_review.review_id = review.id
      AND role.name IN ('fet_lead', 'fet_member')
)
AND NOT EXISTS (
    SELECT 1
    FROM dossier_doc existing
    WHERE existing.dossier_id = review.dossier_id
      AND existing.doc_id = letter.id
);

WITH team_dossiers AS (
    SELECT DISTINCT
        dossier.id AS dossier_id,
        dossier.faculty_id,
        TRIM(faculty.first_name || ' ' || faculty.last_name) AS display_name
    FROM review
    JOIN review_type ON review_type.id = review.type_id AND review_type.type <> 'annual'
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty ON faculty.id = dossier.faculty_id
    JOIN fac_review ON fac_review.review_id = review.id
    JOIN role ON role.id = fac_review.role_id AND role.name IN ('fet_lead', 'fet_member')
), leads AS (
    SELECT review.dossier_id, MIN(fac_review.fac_id) AS lead_id
    FROM review
    JOIN fac_review ON fac_review.review_id = review.id
    JOIN role ON role.id = fac_review.role_id AND role.name = 'fet_lead'
    GROUP BY review.dossier_id
), new_docs AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path, is_submitted, is_locked,
        created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        category.id,
        team_dossiers.faculty_id,
        LEFT(team_dossiers.display_name || ' - ' || category.label, 64),
        'seed-dossier-' || team_dossiers.dossier_id || '-' || LPAD(category.sort_order::TEXT, 2, '0') || '.txt',
        TRUE,
        category.label = 'Action Plan for Faculty (Form E)',
        CASE
            WHEN category.label = 'FET recommendation letter' AND leads.lead_id IS NOT NULL THEN leads.lead_id
            ELSE team_dossiers.faculty_id
        END,
        CASE
            WHEN category.label = 'FET recommendation letter' AND leads.lead_id IS NOT NULL THEN leads.lead_id
            ELSE team_dossiers.faculty_id
        END
    FROM team_dossiers
    CROSS JOIN dossier_category category
    LEFT JOIN leads ON leads.dossier_id = team_dossiers.dossier_id
    WHERE category.label <> 'FET letter of dissent'
      AND category.label <> 'FET letter addendum'
      AND category.label <> 'Letter of application'
      AND NOT EXISTS (
        SELECT 1
        FROM dossier_doc existing_link
        JOIN doc existing_doc ON existing_doc.id = existing_link.doc_id
        WHERE existing_link.dossier_id = team_dossiers.dossier_id
          AND existing_doc.category_id = category.id
    )
    RETURNING id, file_path
)
INSERT INTO dossier_doc (dossier_id, doc_id)
SELECT split_part(new_docs.file_path, '-', 3)::INT, new_docs.id
FROM new_docs;

-- FET members who already submitted a course observation have reviewed the dossier.
UPDATE fac_review fr
SET dossier_reviewed_at = COALESCE(
    fr.dossier_reviewed_at,
    (
        SELECT MIN(co.submitted_at)
        FROM course_observation co
        WHERE co.fac_review_id = fr.id
          AND co.status = 'submitted'
    ),
    TIMESTAMPTZ '2026-09-10 12:00:00+00'
)
WHERE EXISTS (
    SELECT 1
    FROM course_observation co
    WHERE co.fac_review_id = fr.id
      AND co.status = 'submitted'
);

UPDATE doc
SET category_id = cover.id
FROM dossier_category cover, dossier_category letter
WHERE cover.label = 'Cover letter'
  AND letter.label = 'Letter of application'
  AND doc.category_id = letter.id;

UPDATE dossier_folder
SET category_id = cover.id
FROM dossier_category cover, dossier_category letter
WHERE cover.label = 'Cover letter'
  AND letter.label = 'Letter of application'
  AND dossier_folder.category_id = letter.id;

-- =============================================================================
-- Scenario checklist matrix (stages 01-21). Email-keyed; see README-TESTING.md.
-- FET pool: Thomas Barnes (lead), James Wheeler + Edward Stone (members).
-- Department chair / division dean: Biology / STEM (Archer / Fleming).
-- =============================================================================

-- Stage 02: no FET, partial unshared dossier.
WITH stage02 AS (
    SELECT id AS faculty_id
    FROM faculty
    WHERE email = 'scenario.02@college.edu'
), dossiers AS (
    INSERT INTO dossier (faculty_id, created_date)
    SELECT faculty_id, DATE '2026-08-25'
    FROM stage02
    RETURNING id, faculty_id
), cover AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path, is_submitted,
        created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        (SELECT id FROM dossier_category WHERE label = 'Cover letter'),
        stage02.faculty_id,
        'Cover letter',
        'seed-scenario-02-cover.txt',
        TRUE,
        stage02.faculty_id,
        stage02.faculty_id
    FROM stage02
    RETURNING id, faculty_id
), vitae AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path, is_submitted,
        created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        (SELECT id FROM dossier_category WHERE label = 'Current curriculum vitae'),
        stage02.faculty_id,
        'Curriculum vitae',
        'seed-scenario-02-cv.txt',
        TRUE,
        stage02.faculty_id,
        stage02.faculty_id
    FROM stage02
    RETURNING id, faculty_id
)
INSERT INTO dossier_doc (dossier_id, doc_id)
SELECT dossiers.id, cover.id
FROM dossiers
JOIN cover ON cover.faculty_id = dossiers.faculty_id
UNION ALL
SELECT dossiers.id, vitae.id
FROM dossiers
JOIN vitae ON vitae.faculty_id = dossiers.faculty_id;

-- Stages 03-21: dossiers (empty / partial / shared / past-complete).
WITH scenario_dossiers (email, created_date, submitted_at) AS (
    VALUES
        ('scenario.03@college.edu', DATE '2026-08-25', NULL::TIMESTAMPTZ),
        ('scenario.04@college.edu', DATE '2026-08-25', NULL),
        ('scenario.05@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.06@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.07@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.08@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.09@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.10@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.11@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.12@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.13@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.14@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.15@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.16@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.17@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.18@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.19@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.20@college.edu', DATE '2026-08-25', TIMESTAMPTZ '2026-09-01 12:00:00+00'),
        ('scenario.21@college.edu', DATE '2025-08-25', TIMESTAMPTZ '2025-09-01 12:00:00+00')
)
INSERT INTO dossier (faculty_id, created_date, submitted_at)
SELECT faculty.id, scenario_dossiers.created_date, scenario_dossiers.submitted_at
FROM scenario_dossiers
JOIN faculty ON faculty.email = scenario_dossiers.email;

-- Stage 04: partial unshared docs only.
WITH stage04 AS (
    SELECT faculty.id AS faculty_id, dossier.id AS dossier_id
    FROM faculty
    JOIN dossier ON dossier.faculty_id = faculty.id
    WHERE faculty.email = 'scenario.04@college.edu'
), new_docs AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path, is_submitted,
        created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        category.id,
        stage04.faculty_id,
        LEFT(category.label, 64),
        'seed-scenario-04-' || category.sort_order || '.txt',
        TRUE,
        stage04.faculty_id,
        stage04.faculty_id
    FROM stage04
    CROSS JOIN dossier_category category
    WHERE category.label IN (
        'Cover letter',
        'Current curriculum vitae',
        'Self-evaluations (Forms A1 and A2)'
    )
    RETURNING id, faculty_id
)
INSERT INTO dossier_doc (dossier_id, doc_id)
SELECT stage04.dossier_id, new_docs.id
FROM new_docs
JOIN stage04 ON stage04.faculty_id = new_docs.faculty_id;

-- Stages 05-21 (except 04 handled above): fill dossier sections for shared / complete packets.
WITH team_dossiers AS (
    SELECT
        dossier.id AS dossier_id,
        dossier.faculty_id,
        TRIM(faculty.first_name || ' ' || faculty.last_name) AS display_name,
        faculty.email
    FROM faculty
    JOIN dossier ON dossier.faculty_id = faculty.id
    WHERE faculty.email IN (
        'scenario.05@college.edu',
        'scenario.06@college.edu',
        'scenario.07@college.edu',
        'scenario.08@college.edu',
        'scenario.09@college.edu',
        'scenario.10@college.edu',
        'scenario.11@college.edu',
        'scenario.12@college.edu',
        'scenario.13@college.edu',
        'scenario.14@college.edu',
        'scenario.15@college.edu',
        'scenario.16@college.edu',
        'scenario.17@college.edu',
        'scenario.18@college.edu',
        'scenario.19@college.edu',
        'scenario.20@college.edu',
        'scenario.21@college.edu'
    )
), lead AS (
    SELECT id AS lead_id
    FROM faculty
    WHERE email = 'thomas.barnes@college.edu'
), new_docs AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path, is_submitted, is_locked,
        created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        category.id,
        team_dossiers.faculty_id,
        LEFT(team_dossiers.display_name || ' - ' || category.label, 64),
        'seed-scenario-' || split_part(split_part(team_dossiers.email, '@', 1), '.', 2)
            || '-' || LPAD(category.sort_order::TEXT, 2, '0') || '.txt',
        TRUE,
        category.label = 'Action Plan for Faculty (Form E)',
        CASE
            WHEN category.label = 'FET recommendation letter' THEN lead.lead_id
            ELSE team_dossiers.faculty_id
        END,
        CASE
            WHEN category.label = 'FET recommendation letter' THEN lead.lead_id
            ELSE team_dossiers.faculty_id
        END
    FROM team_dossiers
    CROSS JOIN dossier_category category
    CROSS JOIN lead
    WHERE category.label <> 'FET letter of dissent'
      AND category.label <> 'FET letter addendum'
      AND category.label <> 'Letter of application'
      AND (
          category.label <> 'FET recommendation letter'
          OR split_part(split_part(team_dossiers.email, '@', 1), '.', 2)::INT >= 9
      )
    RETURNING id, faculty_id, file_path
)
INSERT INTO dossier_doc (dossier_id, doc_id)
SELECT team_dossiers.dossier_id, new_docs.id
FROM new_docs
JOIN team_dossiers ON team_dossiers.faculty_id = new_docs.faculty_id;

-- Reviews for stages 03-21. 03-05, 07, 15, and 16 use advancement + tenure so their
-- FET deadlines fall in spring and they read as on schedule. 06, 08, and 09 stay on
-- the fall advancement calendar as the behind-schedule examples.
WITH scenario_reviews (
    email, review_type, date_started, date_due,
    fet_forward, at_forward, provost_forward, pres_approve, bot_approve,
    fet_forward_changed_at, at_changed_at, provost_changed_at, pres_changed_at, bot_changed_at,
    lor_sent
) AS (
    VALUES
        ('scenario.03@college.edu', 'advancement_+_tenure', DATE '2026-09-08', DATE '2027-05-09',
         FALSE, FALSE, FALSE, FALSE, FALSE,
         NULL::TIMESTAMPTZ, NULL::TIMESTAMPTZ, NULL::TIMESTAMPTZ, NULL::TIMESTAMPTZ, NULL::TIMESTAMPTZ,
         FALSE),
        ('scenario.04@college.edu', 'advancement_+_tenure', DATE '2026-09-08', DATE '2027-05-09',
         FALSE, FALSE, FALSE, FALSE, FALSE,
         NULL, NULL, NULL, NULL, NULL, FALSE),
        ('scenario.05@college.edu', 'advancement_+_tenure', DATE '2026-09-08', DATE '2027-05-09',
         FALSE, FALSE, FALSE, FALSE, FALSE,
         NULL, NULL, NULL, NULL, NULL, FALSE),
        ('scenario.06@college.edu', 'advancement', DATE '2026-09-08', DATE '2026-09-01',
         FALSE, FALSE, FALSE, FALSE, FALSE,
         NULL, NULL, NULL, NULL, NULL, FALSE),
        ('scenario.07@college.edu', 'advancement_+_tenure', DATE '2026-09-08', DATE '2027-05-09',
         FALSE, FALSE, FALSE, FALSE, FALSE,
         NULL, NULL, NULL, NULL, NULL, FALSE),
        ('scenario.08@college.edu', 'advancement', DATE '2026-09-08', DATE '2027-05-09',
         FALSE, FALSE, FALSE, FALSE, FALSE,
         NULL, NULL, NULL, NULL, NULL, FALSE),
        ('scenario.09@college.edu', 'advancement', DATE '2026-09-08', DATE '2027-05-09',
         FALSE, FALSE, FALSE, FALSE, FALSE,
         NULL, NULL, NULL, NULL, NULL, TRUE),
        ('scenario.10@college.edu', 'advancement', DATE '2026-09-08', DATE '2027-05-09',
         FALSE, FALSE, FALSE, FALSE, FALSE,
         NULL, NULL, NULL, NULL, NULL, TRUE),
        ('scenario.11@college.edu', 'advancement', DATE '2026-09-08', DATE '2027-05-09',
         FALSE, FALSE, FALSE, FALSE, FALSE,
         NULL, NULL, NULL, NULL, NULL, TRUE),
        ('scenario.12@college.edu', 'advancement', DATE '2026-09-08', DATE '2027-05-09',
         FALSE, FALSE, FALSE, FALSE, FALSE,
         NULL, NULL, NULL, NULL, NULL, TRUE),
        ('scenario.13@college.edu', 'advancement', DATE '2026-09-08', DATE '2027-05-09',
         FALSE, FALSE, FALSE, FALSE, FALSE,
         NULL, NULL, NULL, NULL, NULL, TRUE),
        ('scenario.14@college.edu', 'advancement', DATE '2026-09-08', DATE '2027-05-09',
         FALSE, FALSE, FALSE, FALSE, FALSE,
         NULL, NULL, NULL, NULL, NULL, TRUE),
        ('scenario.15@college.edu', 'advancement_+_tenure', DATE '2026-09-08', DATE '2027-05-09',
         FALSE, FALSE, FALSE, FALSE, FALSE,
         NULL, NULL, NULL, NULL, NULL, TRUE),
        ('scenario.16@college.edu', 'advancement_+_tenure', DATE '2026-09-08', DATE '2027-05-09',
         FALSE, FALSE, FALSE, FALSE, FALSE,
         NULL, NULL, NULL, NULL, NULL, TRUE),
        ('scenario.17@college.edu', 'advancement', DATE '2026-09-08', DATE '2026-11-15',
         TRUE, FALSE, FALSE, FALSE, FALSE,
         TIMESTAMPTZ '2026-09-25 18:00:00+00', NULL, NULL, NULL, NULL, TRUE),
        ('scenario.18@college.edu', 'advancement', DATE '2026-09-08', DATE '2026-11-20',
         TRUE, TRUE, TRUE, TRUE, FALSE,
         TIMESTAMPTZ '2026-09-25 18:00:00+00', TIMESTAMPTZ '2026-10-01 18:00:00+00', NULL, NULL, NULL, TRUE),
        ('scenario.19@college.edu', 'advancement', DATE '2026-09-08', DATE '2026-12-01',
         TRUE, TRUE, TRUE, TRUE, FALSE,
         TIMESTAMPTZ '2026-09-25 18:00:00+00', TIMESTAMPTZ '2026-10-01 18:00:00+00',
         TIMESTAMPTZ '2026-10-10 18:00:00+00', NULL, NULL, TRUE),
        ('scenario.20@college.edu', 'tenure', DATE '2026-09-08', DATE '2026-12-01',
         TRUE, TRUE, TRUE, TRUE, FALSE,
         TIMESTAMPTZ '2026-09-25 18:00:00+00', TIMESTAMPTZ '2026-10-01 18:00:00+00',
         TIMESTAMPTZ '2026-10-10 18:00:00+00', TIMESTAMPTZ '2026-10-20 18:00:00+00', NULL, TRUE),
        ('scenario.21@college.edu', 'tenure', DATE '2025-09-08', DATE '2026-05-09',
         TRUE, TRUE, TRUE, TRUE, TRUE,
         TIMESTAMPTZ '2025-10-20 18:00:00+00', TIMESTAMPTZ '2025-11-01 18:00:00+00',
         TIMESTAMPTZ '2025-11-15 18:00:00+00', TIMESTAMPTZ '2025-12-01 18:00:00+00',
         TIMESTAMPTZ '2026-01-15 18:00:00+00', TRUE)
)
INSERT INTO review (
    type_id, dossier_id,
    fet_forward, at_forward, provost_forward, pres_approve, bot_approve,
    fet_forward_changed_at, at_changed_at, provost_changed_at, pres_changed_at, bot_changed_at,
    date_started, date_due,
    lor_sent_at, lor_sent_candidate, lor_sent_chair, lor_sent_dean,
    created_by_faculty_id, updated_by_faculty_id
)
SELECT
    review_type.id,
    dossier.id,
    scenario_reviews.fet_forward,
    scenario_reviews.at_forward,
    scenario_reviews.provost_forward,
    scenario_reviews.pres_approve,
    scenario_reviews.bot_approve,
    scenario_reviews.fet_forward_changed_at,
    scenario_reviews.at_changed_at,
    scenario_reviews.provost_changed_at,
    scenario_reviews.pres_changed_at,
    scenario_reviews.bot_changed_at,
    scenario_reviews.date_started,
    scenario_reviews.date_due,
    CASE WHEN scenario_reviews.lor_sent THEN
        CASE WHEN scenario_reviews.email = 'scenario.21@college.edu'
            THEN TIMESTAMPTZ '2025-10-15 18:00:00+00'
            ELSE TIMESTAMPTZ '2026-09-20 18:00:00+00'
        END
    ELSE NULL END,
    scenario_reviews.lor_sent,
    scenario_reviews.lor_sent,
    scenario_reviews.lor_sent,
    faculty.id,
    faculty.id
FROM scenario_reviews
JOIN faculty ON faculty.email = scenario_reviews.email
JOIN dossier ON dossier.faculty_id = faculty.id
JOIN review_type ON review_type.type = scenario_reviews.review_type;

-- Candidate + FET team assignments for stages 03-21.
WITH scenario_reviews AS (
    SELECT review.id AS review_id, faculty.email, faculty.id AS faculty_id
    FROM review
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty ON faculty.id = dossier.faculty_id
    WHERE faculty.email LIKE 'scenario.%@college.edu'
      AND faculty.email <> 'scenario.01@college.edu'
      AND faculty.email <> 'scenario.02@college.edu'
), lead AS (
    SELECT id FROM faculty WHERE email = 'thomas.barnes@college.edu'
), member_a AS (
    SELECT id FROM faculty WHERE email = 'james.wheeler@college.edu'
), member_b AS (
    SELECT id FROM faculty WHERE email = 'edward.stone@college.edu'
)
INSERT INTO fac_review (fac_id, role_id, review_id)
SELECT scenario_reviews.faculty_id, candidate_role.id, scenario_reviews.review_id
FROM scenario_reviews
JOIN role candidate_role ON candidate_role.name = 'faculty_member'
UNION ALL
SELECT lead.id, lead_role.id, scenario_reviews.review_id
FROM scenario_reviews
CROSS JOIN lead
JOIN role lead_role ON lead_role.name = 'fet_lead'
UNION ALL
SELECT member_a.id, member_role.id, scenario_reviews.review_id
FROM scenario_reviews
CROSS JOIN member_a
JOIN role member_role ON member_role.name = 'fet_member'
UNION ALL
SELECT member_b.id, member_role.id, scenario_reviews.review_id
FROM scenario_reviews
CROSS JOIN member_b
JOIN role member_role ON member_role.name = 'fet_member';

-- Course observations for stages 07+ (and 21).
WITH observation_team AS (
    SELECT
        fr.id AS fac_review_id,
        fr.fac_id AS observer_id,
        TRIM(candidate.first_name || ' ' || candidate.last_name) AS candidate_name,
        CASE
            WHEN candidate.email = 'scenario.21@college.edu' THEN DATE '2025-09-20'
            WHEN fr.role_id = (SELECT id FROM role WHERE name = 'fet_lead') THEN DATE '2026-09-15'
            ELSE DATE '2026-09-18'
        END AS observed_date
    FROM fac_review fr
    JOIN review ON review.id = fr.review_id
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty candidate ON candidate.id = dossier.faculty_id
    JOIN role ON role.id = fr.role_id AND role.name IN ('fet_lead', 'fet_member')
    WHERE candidate.email IN (
        'scenario.07@college.edu',
        'scenario.08@college.edu',
        'scenario.09@college.edu',
        'scenario.10@college.edu',
        'scenario.11@college.edu',
        'scenario.12@college.edu',
        'scenario.13@college.edu',
        'scenario.14@college.edu',
        'scenario.15@college.edu',
        'scenario.16@college.edu',
        'scenario.17@college.edu',
        'scenario.18@college.edu',
        'scenario.19@college.edu',
        'scenario.20@college.edu',
        'scenario.21@college.edu'
    )
)
INSERT INTO course_observation (
    content, fac_review_id, source, status, payload, course_observed, observed_on,
    submitted_at, created_by_faculty_id, updated_by_faculty_id
)
SELECT
    'Submitted classroom observation for ' || candidate_name || ' in BIOL 1610.',
    fac_review_id,
    'form',
    'submitted',
    jsonb_build_object(
        'formType', 'c1',
        'facultyName', candidate_name,
        'courseObserved', 'BIOL 1610',
        'date', observed_date::TEXT,
        'numberOfStudents', '24',
        'dayTimeRoom', 'MW 10:00 AM, Room 214',
        'criteria', jsonb_build_array(
            jsonb_build_object('moments', 'Course outcomes were clear and connected to the lesson.', 'comments', '', 'rating', 'Meets Expectations'),
            jsonb_build_object('moments', 'Students participated throughout the class.', 'comments', '', 'rating', 'Meets Expectations'),
            jsonb_build_object('moments', 'Materials were prepared and supported the lesson.', 'comments', '', 'rating', 'Meets Expectations'),
            jsonb_build_object('moments', 'Questions were answered clearly.', 'comments', '', 'rating', 'Meets Expectations')
        ),
        'strengths', 'Clear course structure and student engagement.',
        'questions', '',
        'suggestions', 'Continue using varied discussion and practice activities.',
        'additionalComments', ''
    ),
    'BIOL 1610',
    observed_date,
    observed_date + TIME '18:00',
    observer_id,
    observer_id
FROM observation_team;

UPDATE fac_review fr
SET dossier_reviewed_at = COALESCE(
    fr.dossier_reviewed_at,
    (
        SELECT MIN(co.submitted_at)
        FROM course_observation co
        WHERE co.fac_review_id = fr.id
          AND co.status = 'submitted'
    )
)
WHERE EXISTS (
    SELECT 1
    FROM course_observation co
    WHERE co.fac_review_id = fr.id
      AND co.status = 'submitted'
)
AND EXISTS (
    SELECT 1
    FROM review
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty ON faculty.id = dossier.faculty_id
    WHERE review.id = fr.review_id
      AND faculty.email LIKE 'scenario.%@college.edu'
);

-- Comprehensive review (Form D) for stages 08+.
WITH targets AS (
    SELECT
        review.id AS review_id,
        TRIM(candidate.first_name || ' ' || candidate.last_name) AS candidate_name,
        lead.id AS lead_id,
        TRIM(lead.first_name || ' ' || lead.last_name) AS lead_name,
        CASE WHEN candidate.email = 'scenario.21@college.edu' THEN 'Tenure' ELSE 'Advancement' END AS review_label,
        CASE
            WHEN candidate.email = 'scenario.21@college.edu' THEN TIMESTAMPTZ '2025-10-01 17:00:00+00'
            ELSE TIMESTAMPTZ '2026-09-19 17:00:00+00'
        END AS submitted_at,
        CASE
            WHEN candidate.email = 'scenario.21@college.edu' THEN '2025-10-01'
            ELSE '2026-09-19'
        END AS form_date
    FROM review
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty candidate ON candidate.id = dossier.faculty_id
    JOIN fac_review lead_fr ON lead_fr.review_id = review.id
    JOIN role lead_role ON lead_role.id = lead_fr.role_id AND lead_role.name = 'fet_lead'
    JOIN faculty lead ON lead.id = lead_fr.fac_id
    WHERE candidate.email IN (
        'scenario.08@college.edu',
        'scenario.09@college.edu',
        'scenario.10@college.edu',
        'scenario.11@college.edu',
        'scenario.12@college.edu',
        'scenario.13@college.edu',
        'scenario.14@college.edu',
        'scenario.15@college.edu',
        'scenario.16@college.edu',
        'scenario.17@college.edu',
        'scenario.18@college.edu',
        'scenario.19@college.edu',
        'scenario.20@college.edu',
        'scenario.21@college.edu'
    )
)
INSERT INTO comprehensive_review (
    review_id, source, status, payload, submitted_at,
    created_by_faculty_id, updated_by_faculty_id
)
SELECT
    targets.review_id,
    'form',
    'submitted',
    jsonb_build_object(
        'header', jsonb_build_object(
            'facultyName', targets.candidate_name,
            'date', targets.form_date,
            'undergoing', targets.review_label,
            'reviewerName', targets.lead_name
        ),
        'criteria', jsonb_build_object(
            'teaching', jsonb_build_array(
                jsonb_build_object('evidence', targets.candidate_name || ' course materials align with stated learning outcomes.', 'comments', '', 'impression', 'Meets Expectations'),
                jsonb_build_object('evidence', 'Assignments give students regular opportunities to practice course skills.', 'comments', '', 'impression', 'Meets Expectations'),
                jsonb_build_object('evidence', 'Submitted observations describe clear explanations and active participation.', 'comments', '', 'impression', 'Exceeds Expectations')
            ),
            'professional-development', jsonb_build_array(
                jsonb_build_object('evidence', targets.candidate_name || ' uses feedback to revise course activities.', 'comments', '', 'impression', 'Meets Expectations'),
                jsonb_build_object('evidence', 'Participates in discipline-specific professional learning.', 'comments', '', 'impression', 'Meets Expectations')
            ),
            'service', jsonb_build_array(
                jsonb_build_object('evidence', 'Contributes to department curriculum and student support work.', 'comments', '', 'impression', 'Meets Expectations'),
                jsonb_build_object('evidence', 'Supports program assessment and planning.', 'comments', '', 'impression', 'Meets Expectations')
            )
        ),
        'actionPlan', NULL
    ),
    targets.submitted_at,
    targets.lead_id,
    targets.lead_id
FROM targets;

UPDATE fac_review fr
SET form_d_ack_status = TRUE,
    form_d_ack_at = CASE
        WHEN EXISTS (
            SELECT 1
            FROM review
            JOIN dossier ON dossier.id = review.dossier_id
            JOIN faculty ON faculty.id = dossier.faculty_id
            WHERE review.id = fr.review_id
              AND faculty.email = 'scenario.21@college.edu'
        ) THEN TIMESTAMPTZ '2025-10-12 18:00:00+00'
        ELSE TIMESTAMPTZ '2026-09-19 18:00:00+00'
    END,
    comprehensive_prepared_at = COALESCE(
        fr.comprehensive_prepared_at,
        CASE
            WHEN EXISTS (
                SELECT 1
                FROM review
                JOIN dossier ON dossier.id = review.dossier_id
                JOIN faculty ON faculty.id = dossier.faculty_id
                WHERE review.id = fr.review_id
                  AND faculty.email = 'scenario.21@college.edu'
            ) THEN TIMESTAMPTZ '2025-10-12 17:00:00+00'
            ELSE TIMESTAMPTZ '2026-09-19 17:00:00+00'
        END
    )
WHERE role_id IN (
    SELECT id FROM role WHERE name IN ('fet_lead', 'fet_member')
)
AND EXISTS (
    SELECT 1
    FROM comprehensive_review
    JOIN review ON review.id = comprehensive_review.review_id
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty ON faculty.id = dossier.faculty_id
    WHERE comprehensive_review.review_id = fr.review_id
      AND comprehensive_review.kind = 'group'
      AND comprehensive_review.status = 'submitted'
      AND faculty.email LIKE 'scenario.%@college.edu'
);

INSERT INTO comprehensive_review (
    review_id, kind, owner_faculty_id, source, status, payload, submitted_at,
    created_by_faculty_id, updated_by_faculty_id
)
SELECT
    review.id,
    'additional',
    member.id,
    'form',
    'submitted',
    jsonb_build_object(
        'header', jsonb_build_object(
            'facultyName', TRIM(candidate.first_name || ' ' || candidate.last_name),
            'date', '2026-09-20',
            'undergoing', 'Advancement',
            'reviewerName', TRIM(member.first_name || ' ' || member.last_name)
        ),
        'criteria', jsonb_build_object(
            'teaching', jsonb_build_array(
                jsonb_build_object('evidence', 'Course materials are present, but outcomes are uneven across sections.', 'comments', '', 'impression', 'Meets Expectations'),
                jsonb_build_object('evidence', 'Some assignments do not give enough practice before major assessments.', 'comments', '', 'impression', 'Does Not Meet Expectations'),
                jsonb_build_object('evidence', 'Observations describe clear explanations in the class I attended.', 'comments', '', 'impression', 'Meets Expectations')
            ),
            'professional-development', jsonb_build_array(
                jsonb_build_object('evidence', TRIM(candidate.first_name || ' ' || candidate.last_name) || ' uses some student feedback to revise activities.', 'comments', '', 'impression', 'Meets Expectations'),
                jsonb_build_object('evidence', 'Professional learning is present but not clearly tied to the dossier evidence.', 'comments', '', 'impression', 'Meets Expectations')
            ),
            'service', jsonb_build_array(
                jsonb_build_object('evidence', 'Department service is documented.', 'comments', '', 'impression', 'Meets Expectations'),
                jsonb_build_object('evidence', 'Program assessment work is listed in the CV.', 'comments', '', 'impression', 'Meets Expectations')
            )
        ),
        'actionPlan', NULL
    ),
    TIMESTAMPTZ '2026-09-20 16:00:00+00',
    member.id,
    member.id
FROM review
JOIN dossier ON dossier.id = review.dossier_id
JOIN faculty candidate ON candidate.id = dossier.faculty_id
JOIN faculty member ON member.email = 'james.wheeler@college.edu'
WHERE candidate.email = 'scenario.08@college.edu';

-- Link LoR docs to reviews for stages 09+.
INSERT INTO doc_review (doc_id, review_id, created_by_faculty_id, updated_by_faculty_id)
SELECT letter.id, review.id, letter.created_by_faculty_id, letter.updated_by_faculty_id
FROM doc letter
JOIN dossier_category category ON category.id = letter.category_id
    AND category.label = 'FET recommendation letter'
JOIN faculty ON faculty.id = letter.faculty_id
JOIN dossier ON dossier.faculty_id = faculty.id
JOIN review ON review.dossier_id = dossier.id
WHERE faculty.email LIKE 'scenario.%@college.edu'
  AND split_part(split_part(faculty.email, '@', 1), '.', 2)::INT >= 9
  AND NOT EXISTS (
      SELECT 1
      FROM doc_review existing
      WHERE existing.doc_id = letter.id
        AND existing.review_id = review.id
  );

UPDATE fac_review fr
SET lor_approval_status = TRUE,
    lor_approval_decided_at = CASE
        WHEN EXISTS (
            SELECT 1
            FROM review
            JOIN dossier ON dossier.id = review.dossier_id
            JOIN faculty ON faculty.id = dossier.faculty_id
            WHERE review.id = fr.review_id
              AND faculty.email = 'scenario.21@college.edu'
        ) THEN TIMESTAMPTZ '2025-10-12 18:00:00+00'
        ELSE TIMESTAMPTZ '2026-09-17 18:00:00+00'
    END
WHERE role_id IN (
    SELECT id FROM role WHERE name IN ('fet_lead', 'fet_member')
)
AND EXISTS (
    SELECT 1
    FROM review
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty ON faculty.id = dossier.faculty_id
    WHERE review.id = fr.review_id
      AND faculty.email LIKE 'scenario.%@college.edu'
      AND split_part(split_part(faculty.email, '@', 1), '.', 2)::INT >= 9
);

-- Candidate responses: stages 10, 12-14, 17-21 (not 11, not 09/15/16 alone).
WITH targets AS (
    SELECT review.id AS review_id, faculty.id AS faculty_id, faculty.email
    FROM review
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty ON faculty.id = dossier.faculty_id
    WHERE faculty.email IN (
        'scenario.10@college.edu',
        'scenario.12@college.edu',
        'scenario.13@college.edu',
        'scenario.14@college.edu',
        'scenario.17@college.edu',
        'scenario.18@college.edu',
        'scenario.19@college.edu',
        'scenario.20@college.edu',
        'scenario.21@college.edu'
    )
), new_responses AS (
    INSERT INTO response (content, is_submitted, created_by_faculty_id, updated_by_faculty_id)
    SELECT
        convert_to('I have reviewed the FET recommendation and appreciate the committee feedback.', 'UTF8'),
        TRUE,
        targets.faculty_id,
        targets.faculty_id
    FROM targets
    RETURNING id, created_by_faculty_id
)
INSERT INTO doc_review (doc_id, review_id, response_id, created_by_faculty_id, updated_by_faculty_id)
SELECT NULL, targets.review_id, new_responses.id, new_responses.created_by_faculty_id, new_responses.created_by_faculty_id
FROM new_responses
JOIN targets ON targets.faculty_id = new_responses.created_by_faculty_id;

-- Dean + chair responses: stages 11-14, 17-21.
WITH targets AS (
    SELECT
        review.id AS review_id,
        TRIM(candidate.first_name || ' ' || candidate.last_name) AS candidate_name,
        candidate.department,
        candidate.division,
        candidate.email
    FROM review
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty candidate ON candidate.id = dossier.faculty_id
    WHERE candidate.email IN (
        'scenario.11@college.edu',
        'scenario.12@college.edu',
        'scenario.13@college.edu',
        'scenario.14@college.edu',
        'scenario.17@college.edu',
        'scenario.18@college.edu',
        'scenario.19@college.edu',
        'scenario.20@college.edu',
        'scenario.21@college.edu'
    )
), reviewers AS (
    SELECT targets.review_id, targets.candidate_name, dean.id AS faculty_id, 'division_dean' AS role_name
    FROM targets
    JOIN faculty_office dean_office ON dean_office.office = 'division_dean'
      AND dean_office.ended_on IS NULL
      AND dean_office.division = targets.division
    JOIN faculty dean ON dean.id = dean_office.faculty_id
    UNION ALL
    SELECT targets.review_id, targets.candidate_name, chair.id AS faculty_id, 'department_chair' AS role_name
    FROM targets
    JOIN faculty_office chair_office ON chair_office.office = 'department_chair'
      AND chair_office.ended_on IS NULL
      AND chair_office.department = targets.department
    JOIN faculty chair ON chair.id = chair_office.faculty_id
), new_responses AS (
    INSERT INTO response (content, is_submitted, created_by_faculty_id, updated_by_faculty_id)
    SELECT
        CASE reviewers.role_name
            WHEN 'division_dean' THEN convert_to(
                format(
                    'I reviewed the FET recommendation for %s (review %s) and support moving the review forward.',
                    reviewers.candidate_name,
                    reviewers.review_id
                ),
                'UTF8'
            )
            ELSE convert_to(
                format(
                    'I reviewed the FET recommendation for %s (review %s) and confirm the department review is complete.',
                    reviewers.candidate_name,
                    reviewers.review_id
                ),
                'UTF8'
            )
        END,
        TRUE,
        reviewers.faculty_id,
        reviewers.faculty_id
    FROM reviewers
    WHERE NOT EXISTS (
        SELECT 1
        FROM doc_review existing
        JOIN response existing_response ON existing_response.id = existing.response_id
        WHERE existing.review_id = reviewers.review_id
          AND existing_response.created_by_faculty_id = reviewers.faculty_id
          AND existing_response.is_submitted
    )
    RETURNING id, created_by_faculty_id, content
)
INSERT INTO doc_review (doc_id, review_id, response_id, created_by_faculty_id, updated_by_faculty_id)
SELECT NULL, reviewers.review_id, new_responses.id,
       new_responses.created_by_faculty_id, new_responses.created_by_faculty_id
FROM new_responses
JOIN reviewers ON reviewers.faculty_id = new_responses.created_by_faculty_id
    AND convert_from(new_responses.content, 'UTF8') LIKE format('%%(review %s)%%', reviewers.review_id);

-- Stage 13: the FET lead revised the letter after every response came in, then the team
-- agreed again and shared it. The first round of responses is set aside (still viewable as
-- previous responses), so the candidate, chair, and dean each respond again.
WITH target AS (
    SELECT review.id AS review_id, review.lor_sent_at AS first_sent_at
    FROM review
    JOIN dossier ON dossier.id = review.dossier_id
    JOIN faculty ON faculty.id = dossier.faculty_id
    WHERE faculty.email = 'scenario.13@college.edu'
), set_aside AS (
    UPDATE response
    SET content = convert_to('[Response to the original letter] ' || convert_from(response.content, 'UTF8'), 'UTF8'),
        created_at = target.first_sent_at + INTERVAL '5 days',
        updated_at = target.first_sent_at + INTERVAL '5 days',
        superseded_at = target.first_sent_at + INTERVAL '10 days'
    FROM doc_review dr, target
    WHERE dr.response_id = response.id
      AND dr.review_id = target.review_id
      AND dr.doc_id IS NULL
    RETURNING response.id
), revised_letter AS (
    UPDATE doc
    SET updated_at = target.first_sent_at + INTERVAL '10 days'
    FROM doc_review dr, dossier_category category, target
    WHERE dr.doc_id = doc.id
      AND dr.review_id = target.review_id
      AND category.id = doc.category_id
      AND category.label = 'FET recommendation letter'
    RETURNING doc.id
), agreed_again AS (
    UPDATE fac_review
    SET lor_approval_decided_at = target.first_sent_at + INTERVAL '10 days 12 hours'
    FROM target
    WHERE fac_review.review_id = target.review_id
      AND fac_review.lor_approval_status IS NOT NULL
    RETURNING fac_review.id
)
UPDATE review
SET lor_revised_at = target.first_sent_at + INTERVAL '10 days',
    lor_sent_at = target.first_sent_at + INTERVAL '11 days'
FROM target
WHERE review.id = target.review_id;

-- Stage 15: FET letter of dissent from a member.
WITH target AS (
    SELECT
        review.id AS review_id,
        faculty.id AS faculty_id,
        member.id AS member_id,
        TRIM(faculty.first_name || ' ' || faculty.last_name) AS display_name,
        dossier.id AS dossier_id
    FROM faculty
    JOIN dossier ON dossier.faculty_id = faculty.id
    JOIN review ON review.dossier_id = dossier.id
    JOIN fac_review member_fr ON member_fr.review_id = review.id
    JOIN role member_role ON member_role.id = member_fr.role_id AND member_role.name = 'fet_member'
    JOIN faculty member ON member.id = member_fr.fac_id
    WHERE faculty.email = 'scenario.15@college.edu'
      AND member.email = 'edward.stone@college.edu'
), dissent_doc AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path, is_submitted,
        created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        (SELECT id FROM dossier_category WHERE label = 'FET letter of dissent'),
        target.faculty_id,
        LEFT(target.display_name || ' FET dissent', 64),
        'seed-scenario-15-dissent.txt',
        TRUE,
        target.member_id,
        target.member_id
    FROM target
    RETURNING id, faculty_id, created_by_faculty_id
), linked AS (
    INSERT INTO dossier_doc (dossier_id, doc_id)
    SELECT target.dossier_id, dissent_doc.id
    FROM dissent_doc
    JOIN target ON target.faculty_id = dissent_doc.faculty_id
    RETURNING doc_id
)
INSERT INTO doc_review (doc_id, review_id, created_by_faculty_id, updated_by_faculty_id)
SELECT dissent_doc.id, target.review_id, dissent_doc.created_by_faculty_id, dissent_doc.created_by_faculty_id
FROM dissent_doc
JOIN target ON target.faculty_id = dissent_doc.faculty_id
WHERE EXISTS (SELECT 1 FROM linked);

UPDATE doc
SET category_id = sample_category.id,
    is_sample = TRUE
FROM dossier_category sample_category
WHERE sample_category.label = 'Sample assignments and assessments'
  AND doc.name = 'Sample Assignment - Clark';

-- Scenario 22-24: past dossiers (1 / 2 / 3) plus a current open dossier, no current FET.
WITH past_cycles (
    email, cycle_key, created_date, submitted_at, date_started, date_due,
    review_type, target_rank, was_approved
) AS (
    VALUES
        -- Vera: year-7 advancement + tenure to associate.
        ('scenario.22@college.edu', 'p1', DATE '2023-08-25', TIMESTAMPTZ '2023-09-01 12:00:00+00',
         DATE '2023-09-08', DATE '2024-05-09', 'advancement_+_tenure', 'Associate Professor'::VARCHAR, TRUE),
        -- Wade: tenure at year 7, then advancement to associate.
        ('scenario.23@college.edu', 'p1', DATE '2022-08-25', TIMESTAMPTZ '2022-09-01 12:00:00+00',
         DATE '2022-09-08', DATE '2023-05-09', 'tenure', NULL::VARCHAR, TRUE),
        ('scenario.23@college.edu', 'p2', DATE '2024-08-25', TIMESTAMPTZ '2024-09-01 12:00:00+00',
         DATE '2024-09-08', DATE '2025-05-09', 'advancement', 'Associate Professor', TRUE),
        -- Xander: tenure at year 7, one unsuccessful advancement, then associate.
        ('scenario.24@college.edu', 'p1', DATE '2021-08-25', TIMESTAMPTZ '2021-09-01 12:00:00+00',
         DATE '2021-09-08', DATE '2022-05-09', 'tenure', NULL::VARCHAR, TRUE),
        ('scenario.24@college.edu', 'p2', DATE '2023-08-25', TIMESTAMPTZ '2023-09-01 12:00:00+00',
         DATE '2023-09-08', DATE '2024-05-09', 'advancement', 'Associate Professor', FALSE),
        ('scenario.24@college.edu', 'p3', DATE '2025-08-25', TIMESTAMPTZ '2025-09-01 12:00:00+00',
         DATE '2025-09-08', DATE '2026-05-09', 'advancement', 'Associate Professor', TRUE)
), past_people AS (
    SELECT
        faculty.id AS faculty_id,
        faculty.email,
        TRIM(faculty.first_name || ' ' || faculty.last_name) AS display_name,
        past_cycles.cycle_key,
        past_cycles.created_date,
        past_cycles.submitted_at,
        past_cycles.date_started,
        past_cycles.date_due,
        past_cycles.review_type,
        past_cycles.target_rank,
        past_cycles.was_approved
    FROM past_cycles
    JOIN faculty ON faculty.email = past_cycles.email
), past_dossiers AS (
    INSERT INTO dossier (faculty_id, created_date, submitted_at)
    SELECT faculty_id, created_date, submitted_at
    FROM past_people
    RETURNING id, faculty_id, created_date
), past_reviews AS (
    INSERT INTO review (
        type_id,
        dossier_id,
        pres_approve,
        provost_forward,
        bot_approve,
        at_forward,
        fet_forward,
        fet_forward_changed_at,
        at_changed_at,
        provost_changed_at,
        pres_changed_at,
        bot_changed_at,
        date_started,
        date_due,
        target_rank,
        lor_sent_at,
        lor_sent_candidate,
        lor_sent_chair,
        lor_sent_dean,
        created_by_faculty_id,
        updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM review_type WHERE type = past_people.review_type),
        past_dossiers.id,
        past_people.was_approved,
        past_people.was_approved,
        past_people.was_approved
            AND past_people.review_type IN ('tenure', 'advancement_+_tenure'),
        past_people.was_approved,
        TRUE,
        past_people.submitted_at + INTERVAL '45 days',
        CASE
            WHEN past_people.was_approved
                THEN past_people.submitted_at + INTERVAL '60 days'
            ELSE NULL
        END,
        CASE
            WHEN past_people.was_approved
                THEN past_people.submitted_at + INTERVAL '75 days'
            ELSE NULL
        END,
        CASE
            WHEN past_people.was_approved
                THEN past_people.submitted_at + INTERVAL '90 days'
            ELSE NULL
        END,
        CASE
            WHEN past_people.was_approved
                AND past_people.review_type IN ('tenure', 'advancement_+_tenure')
                THEN past_people.submitted_at + INTERVAL '120 days'
            ELSE NULL
        END,
        past_people.date_started,
        past_people.date_due,
        past_people.target_rank,
        past_people.submitted_at + INTERVAL '30 days',
        TRUE,
        TRUE,
        TRUE,
        past_people.faculty_id,
        past_people.faculty_id
    FROM past_people
    JOIN past_dossiers
      ON past_dossiers.faculty_id = past_people.faculty_id
     AND past_dossiers.created_date = past_people.created_date
    RETURNING id, dossier_id, created_by_faculty_id
), lead AS (
    SELECT id AS lead_id FROM faculty WHERE email = 'thomas.barnes@college.edu'
), members AS (
    SELECT id AS member_id, email
    FROM faculty
    WHERE email IN ('james.wheeler@college.edu', 'edward.stone@college.edu')
), dossier_docs AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path, is_submitted,
        created_at, created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        category.id,
        past_people.faculty_id,
        LEFT(
            past_people.display_name || ' - ' || past_people.cycle_key || ' - ' || category.label,
            64
        ),
        format(
            'seed-scenario-%s-%s-%s.txt',
            split_part(split_part(past_people.email, '@', 1), '.', 2),
            past_people.cycle_key,
            LPAD(category.sort_order::TEXT, 2, '0')
        ),
        TRUE,
        past_people.submitted_at,
        CASE
            WHEN category.label = 'FET recommendation letter' THEN lead.lead_id
            ELSE past_people.faculty_id
        END,
        CASE
            WHEN category.label = 'FET recommendation letter' THEN lead.lead_id
            ELSE past_people.faculty_id
        END
    FROM past_people
    CROSS JOIN dossier_category category
    CROSS JOIN lead
    WHERE category.label IN (
        'Cover letter',
        'Current curriculum vitae',
        'MOUs/LOAs',
        'Syllabi — at least the last 3 years',
        'Sample assignments and assessments',
        'Self-evaluations (Forms A1 and A2)',
        'FET recommendation letter'
    )
    RETURNING id, faculty_id, name, category_id, created_by_faculty_id, created_at
), linked_docs AS (
    INSERT INTO dossier_doc (dossier_id, doc_id)
    SELECT past_dossiers.id, dossier_docs.id
    FROM dossier_docs
    JOIN past_people
      ON past_people.faculty_id = dossier_docs.faculty_id
     AND dossier_docs.name LIKE
         past_people.display_name || ' - ' || past_people.cycle_key || ' - %'
    JOIN past_dossiers
      ON past_dossiers.faculty_id = past_people.faculty_id
     AND past_dossiers.created_date = past_people.created_date
    RETURNING dossier_id, doc_id
), letter_links AS (
    INSERT INTO doc_review (doc_id, review_id, created_by_faculty_id, updated_by_faculty_id)
    SELECT
        dossier_docs.id,
        past_reviews.id,
        dossier_docs.created_by_faculty_id,
        dossier_docs.created_by_faculty_id
    FROM dossier_docs
    JOIN dossier_category ON dossier_category.id = dossier_docs.category_id
        AND dossier_category.label = 'FET recommendation letter'
    JOIN past_people
      ON past_people.faculty_id = dossier_docs.faculty_id
     AND dossier_docs.name LIKE
         past_people.display_name || ' - ' || past_people.cycle_key || ' - %'
    JOIN past_dossiers
      ON past_dossiers.faculty_id = past_people.faculty_id
     AND past_dossiers.created_date = past_people.created_date
    JOIN past_reviews ON past_reviews.dossier_id = past_dossiers.id
    RETURNING review_id
), candidate_assignments AS (
    INSERT INTO fac_review (fac_id, role_id, review_id)
    SELECT
        past_reviews.created_by_faculty_id,
        (SELECT id FROM role WHERE name = 'faculty_member'),
        past_reviews.id
    FROM past_reviews
    RETURNING id
), lead_assignments AS (
    INSERT INTO fac_review (
        fac_id, role_id, review_id,
        lor_approval_status, lor_approval_decided_at,
        form_d_ack_status, form_d_ack_at, dossier_reviewed_at,
        comprehensive_prepared_at
    )
    SELECT
        lead.lead_id,
        (SELECT id FROM role WHERE name = 'fet_lead'),
        past_reviews.id,
        TRUE,
        TIMESTAMPTZ '2023-10-12 18:00:00+00',
        TRUE,
        TIMESTAMPTZ '2023-10-12 18:00:00+00',
        TIMESTAMPTZ '2023-10-01 18:00:00+00',
        TIMESTAMPTZ '2023-10-08 18:00:00+00'
    FROM past_reviews
    CROSS JOIN lead
    RETURNING id
), member_assignments AS (
    INSERT INTO fac_review (
        fac_id, role_id, review_id,
        lor_approval_status, lor_approval_decided_at,
        form_d_ack_status, form_d_ack_at, dossier_reviewed_at,
        comprehensive_prepared_at
    )
    SELECT
        members.member_id,
        (SELECT id FROM role WHERE name = 'fet_member'),
        past_reviews.id,
        TRUE,
        TIMESTAMPTZ '2023-10-12 18:00:00+00',
        TRUE,
        TIMESTAMPTZ '2023-10-12 18:00:00+00',
        TIMESTAMPTZ '2023-10-01 18:00:00+00',
        TIMESTAMPTZ '2023-10-08 18:00:00+00'
    FROM past_reviews
    CROSS JOIN members
    RETURNING id
), current_open AS (
    INSERT INTO dossier (faculty_id, created_date)
    SELECT DISTINCT faculty_id, DATE '2026-08-25'
    FROM past_people
    RETURNING id
)
SELECT
    (SELECT COUNT(*) FROM past_dossiers) AS past_dossier_count,
    (SELECT COUNT(*) FROM past_reviews) AS past_review_count,
    (SELECT COUNT(*) FROM linked_docs) AS linked_doc_count,
    (SELECT COUNT(*) FROM letter_links) AS letter_link_count,
    (SELECT COUNT(*) FROM candidate_assignments) AS candidate_count,
    (SELECT COUNT(*) FROM lead_assignments) AS lead_count,
    (SELECT COUNT(*) FROM member_assignments) AS member_count,
    (SELECT COUNT(*) FROM current_open) AS current_open_count;

-- Vera (22 PastDossier 1 w/dissent): letter of dissent on her single past dossier.
WITH target AS (
    SELECT
        review.id AS review_id,
        faculty.id AS faculty_id,
        member.id AS member_id,
        TRIM(faculty.first_name || ' ' || faculty.last_name) AS display_name,
        dossier.id AS dossier_id
    FROM faculty
    JOIN dossier ON dossier.faculty_id = faculty.id
        AND dossier.created_date = DATE '2023-08-25'
        AND dossier.submitted_at IS NOT NULL
    JOIN review ON review.dossier_id = dossier.id
    JOIN fac_review member_fr ON member_fr.review_id = review.id
    JOIN role member_role ON member_role.id = member_fr.role_id AND member_role.name = 'fet_member'
    JOIN faculty member ON member.id = member_fr.fac_id
    WHERE faculty.email = 'scenario.22@college.edu'
      AND member.email = 'edward.stone@college.edu'
), dissent_doc AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path, is_submitted,
        created_at, created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        (SELECT id FROM dossier_category WHERE label = 'FET letter of dissent'),
        target.faculty_id,
        LEFT(target.display_name || ' FET dissent', 64),
        'seed-scenario-22-dissent.txt',
        TRUE,
        TIMESTAMPTZ '2023-10-14 18:00:00+00',
        target.member_id,
        target.member_id
    FROM target
    RETURNING id, faculty_id, created_by_faculty_id
), linked AS (
    INSERT INTO dossier_doc (dossier_id, doc_id)
    SELECT target.dossier_id, dissent_doc.id
    FROM dissent_doc
    JOIN target ON target.faculty_id = dissent_doc.faculty_id
    RETURNING doc_id
)
INSERT INTO doc_review (doc_id, review_id, created_by_faculty_id, updated_by_faculty_id)
SELECT dissent_doc.id, target.review_id, dissent_doc.created_by_faculty_id, dissent_doc.created_by_faculty_id
FROM dissent_doc
JOIN target ON target.faculty_id = dissent_doc.faculty_id
WHERE EXISTS (SELECT 1 FROM linked);

-- Vera (22): three files in each past-dossier category that allows more than one.
-- Cover letter stays a single file. Categories that already have one file get two more.
WITH target AS (
    SELECT
        faculty.id AS faculty_id,
        dossier.id AS dossier_id,
        dossier.submitted_at
    FROM faculty
    JOIN dossier ON dossier.faculty_id = faculty.id
        AND dossier.created_date = DATE '2023-08-25'
        AND dossier.submitted_at IS NOT NULL
    WHERE faculty.email = 'scenario.22@college.edu'
), extra_files (category_label, file_name, file_key, day_offset) AS (
    VALUES
        ('Current curriculum vitae', 'Curriculum vitae 2021', 'cv-2021', 1),
        ('Current curriculum vitae', 'Curriculum vitae 2022', 'cv-2022', 2),
        ('MOU/LOA', 'MOU 2021', 'mou-2021', 1),
        ('MOU/LOA', 'MOU 2022', 'mou-2022', 2),
        ('Syllabi — at least the last 3 years', 'Biology 1010 syllabus', 'syllabus-1010', 1),
        ('Syllabi — at least the last 3 years', 'Biology 1610 syllabus', 'syllabus-1610', 2),
        ('Sample assignments and assessments', 'Lab report rubric', 'assignment-lab', 1),
        ('Sample assignments and assessments', 'Midterm assessment', 'assignment-midterm', 2),
        ('Self-evaluations (Forms A1 and A2)', 'Form A1 (in person/IVC) 2022', 'self-a1-2022', 1),
        ('Self-evaluations (Forms A1 and A2)', 'Form A2 (online) 2023', 'self-a2-2023', 2),
        ('Faculty Development Plan (From the last 3 years)', 'Development plan 2021', 'development-2021', 1),
        ('Faculty Development Plan (From the last 3 years)', 'Development plan 2022', 'development-2022', 2),
        ('Faculty Development Plan (From the last 3 years)', 'Development plan 2023', 'development-2023', 3),
        ('Division + department materials', 'Department teaching notes', 'division-notes', 1),
        ('Division + department materials', 'Division assessment report', 'division-assessment', 2),
        ('Division + department materials', 'Program review excerpt', 'division-program', 3),
        ('Service to Snow', 'Curriculum committee', 'service-snow-curriculum', 1),
        ('Service to Snow', 'Search committee', 'service-snow-search', 2),
        ('Service to Snow', 'Faculty senate notes', 'service-snow-senate', 3),
        ('Service to the community', 'Science fair judging', 'service-community-fair', 1),
        ('Service to the community', 'Watershed workshop', 'service-community-watershed', 2),
        ('Service to the community', 'Museum volunteer letter', 'service-community-museum', 3),
        ('Other', 'Conference abstract', 'other-abstract', 1),
        ('Other', 'Grant summary', 'other-grant', 2),
        ('Other', 'Colleague note', 'other-note', 3),
        ('Annual Evaluations', 'Annual evaluation 2021', 'annual-2021', 1),
        ('Annual Evaluations', 'Annual evaluation 2022', 'annual-2022', 2),
        ('Annual Evaluations', 'Annual evaluation 2023', 'annual-2023', 3),
        ('Action Plan for Faculty (Form E)', 'Action plan progress 2021', 'action-2021', 1),
        ('Action Plan for Faculty (Form E)', 'Action plan progress 2022', 'action-2022', 2),
        ('Action Plan for Faculty (Form E)', 'Action plan progress 2023', 'action-2023', 3)
), inserted AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path, is_submitted,
        created_at, created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        category.id,
        target.faculty_id,
        extra_files.file_name,
        'seed-scenario-22-p1-' || extra_files.file_key || '.txt',
        TRUE,
        target.submitted_at + (extra_files.day_offset * INTERVAL '1 day'),
        target.faculty_id,
        target.faculty_id
    FROM extra_files
    JOIN dossier_category category ON category.label = extra_files.category_label
    CROSS JOIN target
    RETURNING id, faculty_id
)
INSERT INTO dossier_doc (dossier_id, doc_id)
SELECT target.dossier_id, inserted.id
FROM inserted
JOIN target ON target.faculty_id = inserted.faculty_id;

-- Finished interim review with no later review and only the submitted dossier.
-- The next time this faculty member opens the dossier, the new cycle choice appears.
WITH new_faculty AS (
    INSERT INTO faculty (first_name, last_name, email, department, division, tenure_status, role_id, rank)
    VALUES (
        'Eden',
        '29 Review Finished',
        'scenario.29@college.edu',
        'English',
        'Seed',
        'On Track',
        (SELECT id FROM role WHERE name = 'faculty_member'),
        'Assistant Professor'
    )
    RETURNING id
), new_dossier AS (
    INSERT INTO dossier (faculty_id, created_date, submitted_at, needs_cycle_choice)
    SELECT id, DATE '2024-08-25', TIMESTAMPTZ '2025-05-02 17:00:00+00', FALSE
    FROM new_faculty
    RETURNING id, faculty_id
), new_docs AS (
    INSERT INTO doc (
        doctype_id,
        category_id,
        faculty_id,
        name,
        file_path,
        is_submitted,
        file_modified_at,
        created_at,
        created_by_faculty_id,
        updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        category.id,
        new_dossier.faculty_id,
        seed.name,
        'seed-001.txt',
        TRUE,
        seed.modified_at,
        seed.uploaded_at,
        new_dossier.faculty_id,
        new_dossier.faculty_id
    FROM new_dossier
    CROSS JOIN (
        VALUES
            ('Cover letter', 'Cover letter - 29', TIMESTAMPTZ '2025-04-01 12:00:00+00', TIMESTAMPTZ '2025-04-02 15:00:00+00'),
            ('Current curriculum vitae', 'CV - 29', TIMESTAMPTZ '2025-03-20 09:00:00+00', TIMESTAMPTZ '2025-04-02 15:10:00+00'),
            ('Syllabi — at least the last 3 years', 'Syllabus ENGL 1010 - 29', TIMESTAMPTZ '2024-08-12 08:00:00+00', TIMESTAMPTZ '2025-04-03 11:00:00+00'),
            ('Sample assignments and assessments', 'Essay prompt - 29', TIMESTAMPTZ '2025-02-02 10:00:00+00', TIMESTAMPTZ '2025-04-03 11:05:00+00'),
            ('MOUs/LOAs', 'MOU 2024-25 - 29', TIMESTAMPTZ '2024-08-15 12:00:00+00', TIMESTAMPTZ '2024-08-20 12:00:00+00'),
            ('Annual Evaluations', 'Annual evaluation 2024 - 29', TIMESTAMPTZ '2024-04-10 12:00:00+00', TIMESTAMPTZ '2024-04-12 12:00:00+00')
    ) AS seed(label, name, modified_at, uploaded_at)
    JOIN dossier_category category ON category.label = seed.label
    RETURNING id, faculty_id
), linked AS (
    INSERT INTO dossier_doc (dossier_id, doc_id)
    SELECT new_dossier.id, new_docs.id
    FROM new_docs
    JOIN new_dossier ON new_dossier.faculty_id = new_docs.faculty_id
    RETURNING dossier_id
)
INSERT INTO review (
    type_id,
    dossier_id,
    pres_approve,
    provost_forward,
    at_forward,
    fet_forward,
    fet_forward_changed_at,
    date_started,
    date_due,
    created_by_faculty_id,
    updated_by_faculty_id
)
SELECT
    (SELECT id FROM review_type WHERE type = 'interim'),
    new_dossier.id,
    TRUE,
    TRUE,
    TRUE,
    TRUE,
    TIMESTAMPTZ '2024-10-20 18:00:00+00',
    DATE '2024-09-08',
    DATE '2025-05-09',
    new_dossier.faculty_id,
    new_dossier.faculty_id
FROM new_dossier
WHERE EXISTS (SELECT 1 FROM linked);

-- Academic Affairs review scenarios 30-32. Each has an advancement review and the
-- usual FET team. 30 waits for Academic Affairs, 31 was returned with a note and a
-- later due date, and 32 is past the calendar due date but has an admin extension.
-- 30 is advancement + tenure (spring calendar); 31 and 32 stay fall and read as behind.
WITH scenario_aa (
    email, first_name, last_name, submitted_at, aa_status, aa_decided_at, aa_return_note, due_extended_to
) AS (
    VALUES
        ('scenario.30@college.edu', 'Emery', '30 AA Pending',
         TIMESTAMPTZ '2026-09-01 12:00:00+00', 'pending', NULL::TIMESTAMPTZ, NULL, NULL::DATE),
        ('scenario.31@college.edu', 'Frankie', '31 AA Returned',
         NULL, 'returned', TIMESTAMPTZ '2026-09-05 16:00:00+00',
         'Your Faculty Development Plan is missing. Add the plans from the last three years and send the dossier back.',
         DATE '2026-12-11'),
        ('scenario.32@college.edu', 'Gale', '32 Extended Due',
         NULL, NULL, NULL, NULL, DATE '2026-12-11')
), new_faculty AS (
    INSERT INTO faculty (first_name, last_name, email, department, division, tenure_status, role_id, rank)
    SELECT first_name, last_name, email, 'Biology', 'STEM', 'On Track',
           (SELECT id FROM role WHERE name = 'faculty_member'), 'Assistant Professor'
    FROM scenario_aa
    RETURNING id, email
), new_dossier AS (
    INSERT INTO dossier (
        faculty_id, created_date, submitted_at, training_completed,
        aa_status, aa_decided_at, aa_decided_by_staff_id, aa_return_note, due_extended_to
    )
    SELECT
        new_faculty.id,
        DATE '2026-08-25',
        scenario_aa.submitted_at,
        TRUE,
        scenario_aa.aa_status,
        scenario_aa.aa_decided_at,
        CASE WHEN scenario_aa.aa_decided_at IS NULL THEN NULL
            ELSE (SELECT id FROM staff WHERE email = 'b.chapman@college.edu')
        END,
        scenario_aa.aa_return_note,
        scenario_aa.due_extended_to
    FROM new_faculty
    JOIN scenario_aa ON scenario_aa.email = new_faculty.email
    RETURNING id, faculty_id
), new_docs AS (
    INSERT INTO doc (
        doctype_id, category_id, faculty_id, name, file_path, is_submitted,
        created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM doc_type WHERE type = 'pdf'),
        category.id,
        new_faculty.id,
        LEFT(category.label || ' - ' || split_part(split_part(new_faculty.email, '@', 1), '.', 2), 64),
        'seed-001.txt',
        TRUE,
        new_faculty.id,
        new_faculty.id
    FROM new_faculty
    CROSS JOIN dossier_category category
    WHERE category.label IN (
        'Cover letter',
        'Current curriculum vitae',
        'MOUs/LOAs',
        'Syllabi — at least the last 3 years',
        'Sample assignments and assessments',
        'Faculty Development Plan (From the last 3 years)',
        'Self-evaluations (Forms A1 and A2)'
    )
      AND NOT (
          new_faculty.email = 'scenario.31@college.edu'
          AND category.label = 'Faculty Development Plan (From the last 3 years)'
      )
    RETURNING id, faculty_id
), linked AS (
    INSERT INTO dossier_doc (dossier_id, doc_id)
    SELECT new_dossier.id, new_docs.id
    FROM new_docs
    JOIN new_dossier ON new_dossier.faculty_id = new_docs.faculty_id
    RETURNING dossier_id
), new_review AS (
    INSERT INTO review (
        type_id, dossier_id, date_started, date_due, created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM review_type WHERE type = CASE
            WHEN new_faculty.email = 'scenario.30@college.edu' THEN 'advancement_+_tenure'
            ELSE 'advancement'
        END),
        new_dossier.id,
        DATE '2026-09-08',
        DATE '2026-09-01',
        new_dossier.faculty_id,
        new_dossier.faculty_id
    FROM new_dossier
    JOIN new_faculty ON new_faculty.id = new_dossier.faculty_id
    WHERE EXISTS (SELECT 1 FROM linked WHERE linked.dossier_id = new_dossier.id)
    RETURNING id, created_by_faculty_id
)
INSERT INTO fac_review (fac_id, role_id, review_id)
SELECT new_review.created_by_faculty_id, (SELECT id FROM role WHERE name = 'faculty_member'), new_review.id
FROM new_review
UNION ALL
SELECT team.id, (SELECT id FROM role WHERE name = team.role_name), new_review.id
FROM new_review
CROSS JOIN (
    SELECT id, 'fet_lead' AS role_name FROM faculty WHERE email = 'thomas.barnes@college.edu'
    UNION ALL
    SELECT id, 'fet_member' FROM faculty WHERE email = 'james.wheeler@college.edu'
    UNION ALL
    SELECT id, 'fet_member' FROM faculty WHERE email = 'edward.stone@college.edu'
) AS team;

-- Scenario 31 was returned twice: an earlier note about the CV, then the
-- Faculty Development Plan note that dossier.aa_return_note also holds.
INSERT INTO dossier_return_note (dossier_id, note, staff_id, created_at)
SELECT d.id, notes.note, (SELECT id FROM staff WHERE email = 'b.chapman@college.edu'), notes.created_at
FROM dossier d
JOIN faculty f ON f.id = d.faculty_id
CROSS JOIN (
    VALUES
        ('Your curriculum vitae is from 2023. Upload a current CV and send the dossier back.',
         TIMESTAMPTZ '2026-08-28 15:30:00+00'),
        ('Your Faculty Development Plan is missing. Add the plans from the last three years and send the dossier back.',
         TIMESTAMPTZ '2026-09-05 16:00:00+00')
) AS notes (note, created_at)
WHERE f.email = 'scenario.31@college.edu';

-- Dossier files share one stored file per type. The display name stays on the row.
UPDATE doc
SET file_path = CASE doc_type.type
    WHEN 'csv' THEN 'seed/MeritMoney.csv'
    WHEN 'docx' THEN 'seed/Hello_World.docx'
    WHEN 'gif' THEN 'seed/avedeto.gif'
    WHEN 'html' THEN 'seed/Merit Money Template.html'
    WHEN 'jpeg' THEN 'seed/Slide1.jpg'
    WHEN 'jpg' THEN 'seed/Slide1.jpg'
    WHEN 'json' THEN 'seed/package.json'
    WHEN 'm4a' THEN 'seed/RecordM4.m4a'
    WHEN 'md' THEN 'seed/important-things.md'
    WHEN 'mov' THEN 'seed/ScreenRecordingMOV.mov'
    WHEN 'mp3' THEN 'seed/RecordMP3.mp3'
    WHEN 'mp4' THEN 'seed/ScreenRecordingMP4.mp4'
    WHEN 'odp' THEN 'seed/HelloWorldPowerpoint.odp'
    WHEN 'ods' THEN 'seed/Merit Money.ods'
    WHEN 'odt' THEN 'seed/Hello_World.odt'
    WHEN 'pdf' THEN 'seed/UtahJobFlyer.pdf'
    WHEN 'png' THEN 'seed/png_screenshot.png'
    WHEN 'pptx' THEN 'seed/HelloWorldPowerpoint.pptx'
    WHEN 'svg' THEN 'seed/ScreenshotSVG.svg'
    WHEN 'txt' THEN 'seed/ssh_class_tutorial.txt'
    WHEN 'wav' THEN 'seed/cb1286c7.wav'
    WHEN 'webm' THEN 'seed/ScreenRecordingWEBM.webm'
    WHEN 'webp' THEN 'seed/ScreenshotWebp.webp'
    WHEN 'xlsx' THEN 'seed/Merit Money.xlsx'
    WHEN 'xml' THEN 'seed/hello-world.xml'
    WHEN 'zip' THEN 'seed/zipped_ssh_class_tutorial.zip'
    ELSE doc.file_path
END
FROM doc_type
WHERE doc.doctype_id = doc_type.id
  AND doc.is_sample = FALSE;

-- Completed 2020 tenure for every tenured faculty member who still has none.
-- Hire date is seven years before that review (2013-08-19).
WITH needs_tenure AS (
    SELECT faculty.id AS faculty_id
    FROM faculty
    WHERE faculty.tenure_status = 'Tenured'
      AND NOT EXISTS (
        SELECT 1
        FROM dossier
        JOIN review ON review.dossier_id = dossier.id
        JOIN review_type ON review_type.id = review.type_id
        WHERE dossier.faculty_id = faculty.id
          AND review_type.type IN ('tenure', 'advancement_+_tenure')
      )
), new_dossiers AS (
    INSERT INTO dossier (faculty_id, created_date, submitted_at)
    SELECT faculty_id, DATE '2020-08-25', TIMESTAMPTZ '2020-09-01 12:00:00+00'
    FROM needs_tenure
    RETURNING id, faculty_id
), new_reviews AS (
    INSERT INTO review (
        type_id, dossier_id,
        pres_approve, provost_forward, bot_approve, at_forward, fet_forward,
        fet_forward_changed_at, date_started, date_due,
        lor_sent_at, lor_sent_candidate, lor_sent_chair, lor_sent_dean,
        created_by_faculty_id, updated_by_faculty_id
    )
    SELECT
        (SELECT id FROM review_type WHERE type = 'tenure'),
        new_dossiers.id,
        TRUE, TRUE, TRUE, TRUE, TRUE,
        TIMESTAMPTZ '2020-10-20 18:00:00+00',
        DATE '2020-09-08',
        DATE '2021-05-09',
        TIMESTAMPTZ '2020-10-15 18:00:00+00',
        TRUE, TRUE, TRUE,
        new_dossiers.faculty_id,
        new_dossiers.faculty_id
    FROM new_dossiers
    RETURNING id, created_by_faculty_id
), new_responses AS (
    INSERT INTO response (content, is_submitted, created_by_faculty_id, updated_by_faculty_id)
    SELECT
        convert_to('I received the Faculty Evaluation Team letter and submitted my response.', 'UTF8'),
        TRUE,
        new_reviews.created_by_faculty_id,
        new_reviews.created_by_faculty_id
    FROM new_reviews
    RETURNING id, created_by_faculty_id
), new_links AS (
    INSERT INTO doc_review (doc_id, review_id, response_id, created_by_faculty_id, updated_by_faculty_id)
    SELECT
        NULL,
        new_reviews.id,
        new_responses.id,
        new_responses.created_by_faculty_id,
        new_responses.created_by_faculty_id
    FROM new_responses
    JOIN new_reviews ON new_reviews.created_by_faculty_id = new_responses.created_by_faculty_id
    RETURNING review_id
), pool AS (
    SELECT id
    FROM faculty
    WHERE email IN (
        'thomas.barnes@college.edu',
        'robert.grant@college.edu',
        'edward.stone@college.edu',
        'james.wheeler@college.edu'
    )
), teams AS (
    SELECT
        new_reviews.id AS review_id,
        new_reviews.created_by_faculty_id AS faculty_id,
        (
            SELECT pool.id
            FROM pool
            WHERE pool.id <> new_reviews.created_by_faculty_id
            ORDER BY pool.id
            LIMIT 1
        ) AS lead_id
    FROM new_reviews
)
INSERT INTO fac_review (fac_id, role_id, review_id)
SELECT teams.faculty_id, candidate_role.id, teams.review_id
FROM teams
JOIN role candidate_role ON candidate_role.name = 'faculty_member'
WHERE EXISTS (SELECT 1 FROM new_links)
UNION ALL
SELECT teams.lead_id, lead_role.id, teams.review_id
FROM teams
JOIN role lead_role ON lead_role.name = 'fet_lead'
UNION ALL
SELECT pool.id, member_role.id, teams.review_id
FROM teams
JOIN pool ON pool.id <> teams.faculty_id AND pool.id <> teams.lead_id
JOIN role member_role ON member_role.name = 'fet_member';

-- Hire and rank clocks for faculty who already have seeded reviews.
-- Tenure uses first_hire_date (7 years). Advancement uses rank_started_on
-- (10 semesters as assistant). Scenario 25-28 already set these on insert.
UPDATE faculty
SET
    first_hire_date = clocks.hired_on,
    rank_started_on = clocks.rank_on,
    has_terminal_degree = clocks.has_terminal
FROM (
    VALUES
        -- Current 2026 reviews
        ('david.clark@college.edu',        DATE '2021-08-18', DATE '2021-08-18', TRUE),
        ('laura.parker@college.edu',       DATE '2024-08-18', DATE '2024-08-18', TRUE),
        ('carol.reed@college.edu',         DATE '2024-08-18', DATE '2024-08-18', TRUE),
        ('sandra.foster@college.edu',      DATE '2024-08-18', DATE '2024-08-18', TRUE),
        ('patricia.warren@college.edu',    DATE '2019-08-19', DATE '2019-08-19', TRUE),
        ('jane.doe@college.edu',           DATE '2021-08-18', DATE '2021-08-18', TRUE),
        ('jane.hales@college.edu',         DATE '2021-08-18', DATE '2021-08-18', TRUE),
        ('john.doe@college.edu',           DATE '2019-08-19', DATE '2019-08-19', TRUE),
        -- 2020 tenure, 2026 advancement to professor
        ('margaret.holt@college.edu',      DATE '2013-08-19', DATE '2013-08-19', TRUE),
        ('joseph.christensen@college.edu', DATE '2013-08-19', DATE '2013-08-19', TRUE),
        ('john.olsen@college.edu',         DATE '2013-08-19', DATE '2013-08-19', TRUE),
        ('heber.jensen@college.edu',       DATE '2013-08-19', DATE '2013-08-19', TRUE),
        ('daniel.lund@college.edu',        DATE '2013-08-19', DATE '2013-08-19', TRUE),
        ('john.call@college.edu',          DATE '2013-08-19', DATE '2013-08-19', TRUE),
        ('benjamin.bingham@college.edu',   DATE '2013-08-19', DATE '2013-08-19', TRUE),
        ('hannah.marriott@college.edu',    DATE '2013-08-19', DATE '2013-08-19', TRUE),
        ('jane.nielson@college.edu',       DATE '2013-08-19', DATE '2013-08-19', TRUE),
        ('emily.snow@college.edu',         DATE '2013-08-19', DATE '2013-08-19', TRUE),
        -- 2020 tenure only; current rank starts at that review
        ('john.farnsworth@college.edu',    DATE '2013-08-19', DATE '2020-08-18', TRUE),
        ('isaac.hatch@college.edu',        DATE '2013-08-19', DATE '2020-08-18', TRUE),
        ('jane.romney@college.edu',        DATE '2013-08-19', DATE '2020-08-18', TRUE),
        ('emma.cutler@college.edu',        DATE '2013-08-19', DATE '2020-08-18', TRUE),
        ('jane.ashby@college.edu',         DATE '2013-08-19', DATE '2020-08-18', TRUE),
        -- Scenario pipeline
        ('scenario.20@college.edu',        DATE '2019-08-19', DATE '2019-08-19', TRUE),
        ('scenario.21@college.edu',        DATE '2018-08-20', DATE '2018-08-20', TRUE),
        -- Rank starts the fall after the successful associate review finished.
        ('scenario.22@college.edu',        DATE '2016-08-15', DATE '2024-08-18', TRUE),
        ('scenario.23@college.edu',        DATE '2015-08-17', DATE '2025-08-18', TRUE),
        ('scenario.24@college.edu',        DATE '2014-08-18', DATE '2026-08-18', TRUE),
        -- Interim is fall of year 3. Hire fall 2021, review fall 2024.
        ('scenario.29@college.edu',        DATE '2021-08-18', DATE '2021-08-18', TRUE)
) AS clocks(email, hired_on, rank_on, has_terminal)
WHERE faculty.email = clocks.email;

-- Scenario 03-19 advancement reviews: ten semesters as assistant by fall 2026.
UPDATE faculty
SET
    first_hire_date = DATE '2021-08-18',
    rank_started_on = DATE '2021-08-18',
    has_terminal_degree = TRUE
WHERE email ~ '^scenario\.(0[3-9]|1[0-9])@college\.edu$';

-- Tenured faculty who were just given a 2020 tenure review (or any other
-- tenured row still missing a hire date) were hired into their current rank
-- seven years before that review.
UPDATE faculty
SET
    first_hire_date = DATE '2013-08-19',
    rank_started_on = DATE '2013-08-19',
    has_terminal_degree = TRUE
WHERE tenure_status = 'Tenured'
  AND first_hire_date IS NULL;

-- Rank clock for everyone still without a review-based date. Odd and even ids
-- split eligible faculty from faculty who are still short of the requirement.
UPDATE faculty
SET
    has_terminal_degree = rank IN ('Assistant Professor', 'Professor')
        OR (rank = 'Associate Professor' AND id % 2 = 1),
    rank_started_on = CASE
        WHEN rank = 'Lecturer' THEN DATE '2025-08-18'
        WHEN rank = 'Instructor' AND id % 2 = 1 THEN DATE '2024-08-18'
        WHEN rank = 'Instructor' THEN DATE '2025-08-18'
        WHEN rank = 'Assistant Professor' AND id % 2 = 1 THEN DATE '2019-08-19'
        WHEN rank = 'Assistant Professor' THEN DATE '2023-08-21'
        WHEN rank = 'Associate Professor' AND id % 2 = 1 THEN DATE '2017-08-15'
        WHEN rank = 'Associate Professor' THEN DATE '2018-08-20'
        ELSE DATE '2012-08-18'
    END
WHERE rank_started_on IS NULL;

-- Remaining faculty were hired into the rank they hold, so employment matches.
UPDATE faculty
SET first_hire_date = rank_started_on
WHERE first_hire_date IS NULL;

UPDATE review rv
SET target_rank = CASE f.rank
    WHEN 'Instructor' THEN 'Assistant Professor'
    WHEN 'Assistant Professor' THEN 'Associate Professor'
    WHEN 'Associate Professor' THEN 'Professor'
    ELSE NULL
END
FROM dossier d, faculty f, review_type rt
WHERE d.id = rv.dossier_id
  AND f.id = d.faculty_id
  AND rt.id = rv.type_id
  AND rt.type IN ('advancement', 'advancement_+_tenure', 'advancement_+_interim')
  AND rv.target_rank IS NULL;

-- The open 2026 advancement reviews for the "(past and pres)" faculty have finished
-- observations, Form D, a signed letter, and a candidate response, so they sit at the
-- final packet step and read as on schedule on the fall calendar.
CREATE TEMP TABLE on_track_reviews AS
SELECT
    review.id AS review_id,
    review.dossier_id,
    candidate.id AS candidate_id,
    TRIM(candidate.first_name || ' ' || candidate.last_name) AS candidate_name
FROM review
JOIN review_type ON review_type.id = review.type_id AND review_type.type = 'advancement'
JOIN dossier ON dossier.id = review.dossier_id
JOIN faculty candidate ON candidate.id = dossier.faculty_id
WHERE review.date_started = DATE '2026-09-08'
  AND candidate.email IN (
      'margaret.holt@college.edu',
      'joseph.christensen@college.edu',
      'john.olsen@college.edu',
      'heber.jensen@college.edu',
      'daniel.lund@college.edu',
      'john.call@college.edu',
      'benjamin.bingham@college.edu',
      'hannah.marriott@college.edu',
      'jane.nielson@college.edu',
      'emily.snow@college.edu'
  );

INSERT INTO course_observation (
    content, fac_review_id, source, status, payload, course_observed, observed_on,
    submitted_at, created_by_faculty_id, updated_by_faculty_id
)
SELECT
    'Submitted classroom observation for ' || on_track_reviews.candidate_name || '.',
    fr.id,
    'form',
    'submitted',
    jsonb_build_object(
        'formType', 'c1',
        'facultyName', on_track_reviews.candidate_name,
        'courseObserved', 'Section 001',
        'date', '2026-09-22',
        'numberOfStudents', '26',
        'dayTimeRoom', 'TR 9:00 AM',
        'criteria', jsonb_build_array(
            jsonb_build_object('moments', 'Course outcomes were clear and connected to the lesson.', 'comments', '', 'rating', 'Meets Expectations'),
            jsonb_build_object('moments', 'Students participated throughout the class.', 'comments', '', 'rating', 'Meets Expectations')
        ),
        'strengths', 'Well organized class with steady student participation.',
        'questions', '',
        'suggestions', 'Keep building in short practice activities.',
        'additionalComments', ''
    ),
    'Section 001',
    DATE '2026-09-22',
    TIMESTAMPTZ '2026-09-22 18:00:00+00',
    fr.fac_id,
    fr.fac_id
FROM on_track_reviews
JOIN fac_review fr ON fr.review_id = on_track_reviews.review_id
JOIN role ON role.id = fr.role_id AND role.name IN ('fet_lead', 'fet_member');

INSERT INTO comprehensive_review (
    review_id, source, status, payload, submitted_at,
    created_by_faculty_id, updated_by_faculty_id
)
SELECT
    on_track_reviews.review_id,
    'form',
    'submitted',
    jsonb_build_object(
        'header', jsonb_build_object(
            'facultyName', on_track_reviews.candidate_name,
            'date', '2026-09-29',
            'undergoing', 'Advancement',
            'reviewerName', TRIM(lead.first_name || ' ' || lead.last_name)
        ),
        'criteria', jsonb_build_object(
            'teaching', jsonb_build_array(
                jsonb_build_object('evidence', 'Course materials align with stated learning outcomes.', 'comments', '', 'impression', 'Meets Expectations')
            ),
            'professional-development', jsonb_build_array(
                jsonb_build_object('evidence', 'Takes part in discipline-specific professional learning.', 'comments', '', 'impression', 'Meets Expectations')
            ),
            'service', jsonb_build_array(
                jsonb_build_object('evidence', 'Contributes to department curriculum work.', 'comments', '', 'impression', 'Meets Expectations')
            )
        ),
        'actionPlan', NULL
    ),
    TIMESTAMPTZ '2026-09-29 17:00:00+00',
    lead.id,
    lead.id
FROM on_track_reviews
JOIN fac_review lead_fr ON lead_fr.review_id = on_track_reviews.review_id
JOIN role lead_role ON lead_role.id = lead_fr.role_id AND lead_role.name = 'fet_lead'
JOIN faculty lead ON lead.id = lead_fr.fac_id;

UPDATE fac_review fr
SET dossier_reviewed_at = COALESCE(fr.dossier_reviewed_at, TIMESTAMPTZ '2026-09-22 18:00:00+00'),
    comprehensive_prepared_at = COALESCE(fr.comprehensive_prepared_at, TIMESTAMPTZ '2026-09-29 17:00:00+00'),
    form_d_ack_status = TRUE,
    form_d_ack_at = TIMESTAMPTZ '2026-09-30 18:00:00+00',
    lor_approval_status = TRUE,
    lor_approval_decided_at = TIMESTAMPTZ '2026-10-06 18:00:00+00'
FROM on_track_reviews, role
WHERE fr.review_id = on_track_reviews.review_id
  AND role.id = fr.role_id
  AND role.name IN ('fet_lead', 'fet_member');

-- Their current dossier already holds an FET letter; link it to the review.
INSERT INTO doc_review (doc_id, review_id, created_by_faculty_id, updated_by_faculty_id)
SELECT letter.id, on_track_reviews.review_id, letter.created_by_faculty_id, letter.updated_by_faculty_id
FROM on_track_reviews
JOIN dossier_doc ON dossier_doc.dossier_id = on_track_reviews.dossier_id
JOIN doc letter ON letter.id = dossier_doc.doc_id
JOIN dossier_category category ON category.id = letter.category_id
    AND category.label = 'FET recommendation letter';

UPDATE review
SET lor_sent_at = TIMESTAMPTZ '2026-10-07 18:00:00+00',
    lor_sent_candidate = TRUE,
    lor_sent_chair = TRUE,
    lor_sent_dean = TRUE
FROM on_track_reviews
WHERE review.id = on_track_reviews.review_id;

WITH new_responses AS (
    INSERT INTO response (content, is_submitted, created_by_faculty_id, updated_by_faculty_id)
    SELECT
        convert_to('I have reviewed the FET recommendation and appreciate the committee feedback.', 'UTF8'),
        TRUE,
        on_track_reviews.candidate_id,
        on_track_reviews.candidate_id
    FROM on_track_reviews
    RETURNING id, created_by_faculty_id
)
INSERT INTO doc_review (doc_id, review_id, response_id, created_by_faculty_id, updated_by_faculty_id)
SELECT NULL, on_track_reviews.review_id, new_responses.id, new_responses.created_by_faculty_id, new_responses.created_by_faculty_id
FROM new_responses
JOIN on_track_reviews ON on_track_reviews.candidate_id = new_responses.created_by_faculty_id;

DROP TABLE on_track_reviews;

-- Submitted FET dossiers seeded before the Academic Affairs step count as approved,
-- so existing FET scenarios keep their access.
UPDATE dossier d
SET aa_status = 'approved',
    aa_decided_at = d.submitted_at
WHERE d.submitted_at IS NOT NULL
  AND d.aa_status IS NULL
  AND EXISTS (
      SELECT 1
      FROM review rv
      JOIN review_type rt ON rt.id = rv.type_id
      WHERE rv.dossier_id = d.id
        AND rt.type <> 'annual'
  );

-- Packets A&T already sent on carry a recorded recommendation, since the admin
-- can only send a packet to the Provost after A&T recommends it or not.
UPDATE review
SET at_recommend = TRUE,
    at_recommend_changed_at = COALESCE(at_changed_at, updated_at)
WHERE at_forward = TRUE;

-- FET teams added after the first access window update above still need one, or
-- the lead cannot edit or submit the comprehensive review. Past reviews stay closed.
UPDATE fac_review
SET access_ends_at = NOW() + INTERVAL '6 months'
FROM role, review
WHERE role.id = fac_review.role_id
  AND review.id = fac_review.review_id
  AND role.name IN ('fet_lead', 'fet_member')
  AND fac_review.access_ends_at IS NULL
  AND fac_review.removed_at IS NULL
  AND review.date_started >= DATE '2026-01-01';

-- Sample semester dates so deadlines work before the first Banner pull. The pull
-- overwrites these rows (matched on academic_year and term) with Banner's dates.
INSERT INTO academic_term (academic_year, term, term_code, description, starts_on, ends_on) VALUES
    (2026, 'fall',   'SEEDFA', 'Fall 2026',   '2026-08-17', '2026-12-15'),
    (2026, 'spring', 'SEEDSP', 'Spring 2027', '2027-01-11', '2027-05-15');

ALTER TABLE faculty ALTER COLUMN banner_id DROP DEFAULT;

DROP SEQUENCE seed_banner_id;
