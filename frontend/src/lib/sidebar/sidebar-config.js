const NAV_ITEMS = {
  dossier: {
    label: 'My Faculty Dashboard',
    roleName: 'faculty_member',
    icon: 'dossier',
  },
  actionPlan: {
    label: 'Action Plan',
    roleName: 'faculty_member',
    icon: 'dossier',
    search: { view: 'action-plan' },
  },
  departmentChair: {
    label: 'Dept. Chair',
    roleName: 'department_chair',
    icon: 'dashboard',
  },
  divisionDean: {
    label: 'Division Dean',
    roleName: 'division_dean',
    icon: 'dashboard',
  },
  atc: {
    label: 'A&T',
    roleName: 'atc',
    icon: 'dashboard',
  },
  president: {
    label: 'President',
    roleName: 'president',
    icon: 'dashboard',
  },
  provost: {
    label: 'Provost',
    roleName: 'provost',
    icon: 'dashboard',
  },
  board: {
    label: 'Board',
    roleName: 'board_of_trustees',
    icon: 'dashboard',
  },
  admin: {
    label: 'Admin',
    roleName: 'admin',
    icon: 'dashboard',
  },
}

const ROLE_TABS = {
  faculty_member: ['dossier'],
  department_chair: ['dossier', 'departmentChair'],
  division_dean: ['dossier', 'divisionDean'],
  fet_member: ['dossier', 'fetTeams'],
  fet_lead: ['dossier', 'fetTeams'],
  atc: ['dossier', 'atc'],
  admin: ['admin'],
  president: ['president'],
  provost: ['provost'],
  board_of_trustees: ['board'],
}

const ROLE_LABELS = {
  faculty_member: "Faculty Member",
  department_chair: "Dept. Chair",
  division_dean: "Division Dean",
  fet_member: "FET Member",
  fet_lead: "FET Lead",
  atc: "A&T",
  president: "President",
  provost: "Provost",
  board_of_trustees: "Board",
  admin: "Admin",
};

export { NAV_ITEMS, ROLE_TABS, ROLE_LABELS }
