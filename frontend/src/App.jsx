import { useEffect, useState } from "react";
import axios from "axios";
import {
  LayoutDashboard,
  Users,
  CalendarDays,
  ClipboardCheck,
  FileText,
  Bot,
  Settings,
  Bell,
  Search,
  Menu,
  Plus,
  Pencil,
  Trash2,
  X,
  Check,
  Ban,
  Wallet,
  Briefcase,
} from "lucide-react";
import "./App.css";

const API = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8001";
axios.interceptors.request.use((config) => {
  const token = localStorage.getItem("evaToken");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

function App() {
  const [active, setActive] = useState("Dashboard");
  const [payroll, setPayroll] = useState([]);
const [showPayrollForm, setShowPayrollForm] = useState(false);
const [payrollData, setPayrollData] = useState({
  employee_name: "",
  month: "December",
  year: new Date().getFullYear(),
  basic_salary: "",
  hra: "",
  allowances: "",
  deductions: ""
});

// RECRUITMENT STATES
const [jobs, setJobs] = useState([]);
const [applications, setApplications] = useState([]);
const [showJobForm, setShowJobForm] = useState(false);
const [editingJobId, setEditingJobId] = useState(null);

const [jobData, setJobData] = useState({
  job_title: "",
  department: "",
  location: "",
  employment_type: "Full-time",
  description: "",
  openings: 1
});
    // AUTHENTICATION
  const [isLoggedIn, setIsLoggedIn] = useState(
  () => Boolean(localStorage.getItem("evaToken"))
);
const [authChecking, setAuthChecking] = useState(true);
  const [loginData, setLoginData] = useState({
    username: "",
    password: ""
  });

  const [registerData, setRegisterData] = useState({
  username: "",
  email: "",
  password: ""
});

const [registerError, setRegisterError] = useState("");
const [registerLoading, setRegisterLoading] = useState(false);
const [showRegister, setShowRegister] = useState(false);
  const [loginError, setLoginError] = useState("");
  const [loginLoading, setLoginLoading] = useState(false);
  const [currentUser, setCurrentUser] = useState(null);

// FETCH PAYROLL RECORDS
useEffect(() => {
  const fetchPayroll = async () => {
    if (currentUser?.role !== "Admin") {
      setPayroll([]);
      return;
    }

    try {
      const response = await axios.get(`${API}/api/payroll`);
      setPayroll(response.data);
    } catch (error) {
      console.error("Error fetching payroll:", error);
    }
  };

  fetchPayroll();
}, [currentUser]);

// FETCH RECRUITMENT DATA
useEffect(() => {
  const fetchRecruitment = async () => {
    if (currentUser?.role !== "Admin") {
      setJobs([]);
      setApplications([]);
      return;
    }

    try {
      const [jobsResponse, applicationsResponse] = await Promise.all([
        axios.get(`${API}/api/jobs`),
        axios.get(`${API}/api/applications`)
      ]);

      setJobs(jobsResponse.data);
      setApplications(applicationsResponse.data);

    } catch (error) {
      console.error("Error fetching recruitment data:", error);
    }
  };

  fetchRecruitment();
}, [currentUser]);

// AUTHENTICATION
useEffect(() => {
  const verifyToken = async () => {
    const token = localStorage.getItem("evaToken");

    if (!token) {
      setIsLoggedIn(false);
      setAuthChecking(false);
      return;
    }

    try {
      const response = await axios.get(`${API}/api/verify`);

      setCurrentUser({
        username: response.data.username,
        role: response.data.role
      });

      setIsLoggedIn(true);

    } catch (error) {
      localStorage.removeItem("evaToken");
      setCurrentUser(null);
      setIsLoggedIn(false);

    } finally {
      setAuthChecking(false);
    }
  };

  verifyToken();
}, []);

  const [employees, setEmployees] = useState([]);
  const [leaves, setLeaves] = useState([]);
  const [policies, setPolicies] = useState([]);

  const [attendance, setAttendance] = useState([]);
  const [attendanceDateFilter, setAttendanceDateFilter] = useState("");

const [attendanceSummary, setAttendanceSummary] = useState({
  total_records: 0,
  present: 0,
  absent: 0
});

const [showAttendanceForm, setShowAttendanceForm] = useState(false);
const [editingAttendanceId, setEditingAttendanceId] = useState(null);

const [attendanceForm, setAttendanceForm] = useState({
  employee_name: "",
  date: "",
  status: "Present"
});

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Employee form
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);

  const [form, setForm] = useState({
    name: "",
    department: "",
    role: ""
  });

  // Leave form
  const [showLeaveForm, setShowLeaveForm] = useState(false);

  const [leaveForm, setLeaveForm] = useState({
    employee_name: "",
    leave_type: "Casual",
    start_date: "",
    end_date: "",
    reason: ""
  });

  // HR Policy form
  const [showPolicyForm, setShowPolicyForm] = useState(false);

  const [policyForm, setPolicyForm] = useState({
    title: "",
    category: "Workplace",
    description: ""
  });

  const [policySearch, setPolicySearch] = useState("");

  // EVA CHATBOT
const [chatMessage, setChatMessage] = useState("");
const [chatHistory, setChatHistory] = useState([]);
const [chatLoading, setChatLoading] = useState(false);

  // CHAT HISTORY
  const [chatSessions, setChatSessions] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("evaChatSessions")) || [];
    } catch {
      return [];
    }
  });

  const [activeChatId, setActiveChatId] = useState(null);
  const [showChatHistory, setShowChatHistory] = useState(false);
  const [chatSearch, setChatSearch] = useState("");
  // DELETE CHAT SESSION
const deleteChatSession = (sessionId) => {
  if (!window.confirm("Are you sure you want to delete this conversation?")) {
    return;
  }

  setChatSessions((previous) =>
    previous.filter((session) => session.id !== sessionId)
  );

  if (activeChatId === sessionId) {
    setActiveChatId(null);
    setChatHistory([]);
  }
};
// RENAME CHAT SESSION
const renameChatSession = (sessionId) => {
  const newTitle = window.prompt("Enter new conversation name:");

  if (!newTitle || !newTitle.trim()) return;

  setChatSessions((previous) =>
    previous.map((session) =>
      session.id === sessionId
        ? { ...session, title: newTitle.trim() }
        : session
    )
  );
};
  // SAVE CHAT HISTORY IN BROWSER
 useEffect(() => {
  localStorage.setItem(
    "evaChatSessions",
    JSON.stringify(chatSessions)
  );

  console.log("EVA Chat Sessions Saved:", chatSessions);
}, [chatSessions]);

  // Sidebar menu
 const menu = [
  { name: "Dashboard", icon: LayoutDashboard },
  ...(currentUser?.role === "Admin"
    ? [{ name: "Employees", icon: Users }]
    : []),
  { name: "Leave Management", icon: CalendarDays },
  { name: "Attendance Management", icon: ClipboardCheck },
  { name: "HR Policies", icon: FileText },
  { name: "Payroll", icon: Wallet },
  ...(currentUser?.role === "Admin"
    ? [{ name: "Recruitment", icon: Briefcase }]
    : []),
  { name: "AI Assistant", icon: Bot },
  { name: "Settings", icon: Settings }
];
  // USER LOGOUT
const handleLogout = () => {
  localStorage.removeItem("evaToken");
  setIsLoggedIn(false);
  setCurrentUser(null);
  setActive("Dashboard");
};
// ADD PAYROLL
const handleAddPayroll = async (e) => {
  e.preventDefault();

  try {
    await axios.post(`${API}/api/payroll`, {
      ...payrollData,
      year: Number(payrollData.year),
      basic_salary: Number(payrollData.basic_salary),
      hra: Number(payrollData.hra || 0),
      allowances: Number(payrollData.allowances || 0),
      deductions: Number(payrollData.deductions || 0)
    });

    alert("Payroll created successfully!");

    setShowPayrollForm(false);

    setPayrollData({
      employee_name: "",
      month: "December",
      year: new Date().getFullYear(),
      basic_salary: "",
      hra: "",
      allowances: "",
      deductions: ""
    });

    const response = await axios.get(`${API}/api/payroll`);
    setPayroll(response.data);

  } catch (error) {
    alert(error.response?.data?.detail || "Failed to create payroll");
  }
};
// CREATE JOB OPENING
const handleAddJob = async (e) => {
  e.preventDefault();

  try {
    await axios.post(`${API}/api/jobs`, {
      ...jobData,
      openings: Number(jobData.openings)
    });

    alert("Job opening created successfully!");
    setShowJobForm(false);

    setJobData({
      job_title: "",
      department: "",
      location: "",
      employment_type: "Full-time",
      description: "",
      openings: 1
    });

    const response = await axios.get(`${API}/api/jobs`);
    setJobs(response.data);

  } catch (error) {
    alert(error.response?.data?.detail || "Failed to create job opening");
  }
};

// EDIT JOB OPENING
const handleEditJob = (job) => {
  setEditingJobId(job.id);

  setJobData({
    job_title: job.job_title,
    department: job.department,
    location: job.location,
    employment_type: job.employment_type,
    description: job.description,
    openings: job.openings
  });

  setShowJobForm(true);
};

// DELETE JOB OPENING
const handleDeleteJob = async (jobId) => {
  if (!window.confirm("Are you sure you want to delete this job?")) {
    return;
  }

  try {
    await axios.delete(`${API}/api/jobs/${jobId}`);

    setJobs((previous) =>
      previous.filter((job) => job.id !== jobId)
    );

    alert("Job opening deleted successfully!");

  } catch (error) {
    alert(error.response?.data?.detail || "Failed to delete job");
  }
};

// SAVE UPDATED JOB
const handleUpdateJob = async (e) => {
  e.preventDefault();

  try {
    await axios.put(`${API}/api/jobs/${editingJobId}`, {
      ...jobData,
      openings: Number(jobData.openings)
    });

    alert("Job opening updated successfully!");

    setShowJobForm(false);
    setEditingJobId(null);

    setJobData({
      job_title: "",
      department: "",
      location: "",
      employment_type: "Full-time",
      description: "",
      openings: 1
    });

    const response = await axios.get(`${API}/api/jobs`);
    setJobs(response.data);

  } catch (error) {
    alert(error.response?.data?.detail || "Failed to update job");
  }
};
// UPDATE CANDIDATE STATUS
const handleUpdateApplicationStatus = async (applicationId, status) => {
  try {
    await axios.patch(
      `${API}/api/applications/${applicationId}/status`,
      null,
      { params: { status } }
    );

    const response = await axios.get(`${API}/api/applications`);
    setApplications(response.data);

    alert("Candidate status updated successfully!");
  } catch (error) {
    alert(error.response?.data?.detail || "Failed to update candidate status");
  }
};

// DELETE CANDIDATE APPLICATION
const handleDeleteApplication = async (applicationId) => {
  if (!window.confirm("Are you sure you want to delete this application?")) {
    return;
  }

  try {
    await axios.delete(`${API}/api/applications/${applicationId}`);

    setApplications((previous) =>
      previous.filter((application) => application.id !== applicationId)
    );

    alert("Application deleted successfully!");

  } catch (error) {
    alert(error.response?.data?.detail || "Failed to delete application");
  }
};
    // USER LOGIN
  const handleLogin = async (event) => {
    event.preventDefault();

    setLoginError("");
    setLoginLoading(true);

    try {
      const response = await axios.post(`${API}/api/login`, loginData);

      localStorage.setItem(
        "evaToken",
        response.data.access_token
      );

      setCurrentUser({
        username: response.data.username,
        role: response.data.role
      });

      setIsLoggedIn(true);
      setLoginData({ username: "", password: "" });

    } catch (error) {
      setLoginError(
        error.response?.data?.detail || "Login failed. Please try again."
      );
    } finally {
      setLoginLoading(false);
    }
  };

  // USER REGISTRATION
const handleRegister = async (event) => {
  event.preventDefault();

  setRegisterError("");
  setRegisterLoading(true);

  try {
    await axios.post(`${API}/api/register`, registerData);

    alert("Registration successful! Please login.");

    setLoginData({
      username: registerData.username,
      password: ""
    });

    setRegisterData({
      username: "",
      email: "",
      password: ""
    });

    setShowRegister(false);

  } catch (error) {
    setRegisterError(
      error.response?.data?.detail ||
      "Registration failed. Please try again."
    );
  } finally {
    setRegisterLoading(false);
  }
};

  // FETCH EMPLOYEES
  const fetchEmployees = async () => {
    setLoading(true);
    setError("");

    try {
      const response = await axios.get(`${API}/api/employees`);
      setEmployees(response.data);
    } catch (error) {
      setError("Unable to load employees. Check backend.");
    } finally {
      setLoading(false);
    }
  };

  // FETCH LEAVES
  const fetchLeaves = async () => {
    try {
      const response = await axios.get(`${API}/api/leaves`);
      setLeaves(response.data);
    } catch (error) {
      setError("Unable to load leave requests.");
    }
  };

  // FETCH HR POLICIES
  const fetchPolicies = async () => {
    try {
      const response = await axios.get(`${API}/api/policies`);
      setPolicies(response.data);
    } catch (error) {
      setError("Unable to load HR policies. Check backend.");
    }
  };
const fetchAttendance = async () => {
  try {
    const response = await axios.get(`${API}/api/attendance`);
    setAttendance(response.data);
  } catch (error) {
    setError("Unable to load attendance records.");
  }
};

const fetchAttendanceSummary = async () => {
  try {
    const response = await axios.get(`${API}/api/attendance/summary`);
    setAttendanceSummary(response.data);
  } catch (error) {
    setError("Unable to load attendance summary.");
  }
};
 // LOAD DATA WHEN MENU CHANGES
useEffect(() => {
  if (
    active === "Dashboard" ||
    active === "Employees" ||
    active === "Leave Management" ||
    active === "Attendance Management"
  ) {
    fetchEmployees();
  }

  if (
    active === "Dashboard" ||
    active === "Leave Management"
  ) {
    fetchLeaves();
  }

  if (active === "HR Policies") {
    fetchPolicies();
  }

  if (active === "Attendance Management") {
    fetchAttendance();
    fetchAttendanceSummary();
  }

}, [active]);
  // ADD EMPLOYEE
  const openAddForm = () => {
    setEditingId(null);
    setForm({
      name: "",
      department: "",
      role: ""
    });
    setShowForm(true);
  };

  // EDIT EMPLOYEE
  const openEditForm = (employee) => {
    setEditingId(employee.id);

    setForm({
      name: employee.name,
      department: employee.department,
      role: employee.role
    });

    setShowForm(true);
  };

  // SAVE EMPLOYEE
  const handleSubmit = async (event) => {
    event.preventDefault();

    try {
      if (editingId) {
        await axios.put(
          `${API}/api/employees/${editingId}`,
          form
        );
      } else {
        await axios.post(`${API}/api/employees`, form);
      }

      setShowForm(false);
      setEditingId(null);

      await fetchEmployees();
    } catch (error) {
      setError("Unable to save employee.");
    }
  };

  // DELETE EMPLOYEE
  const deleteEmployee = async (id) => {
    if (!window.confirm("Delete this employee?")) return;

    try {
      await axios.delete(`${API}/api/employees/${id}`);
      await fetchEmployees();
    } catch (error) {
      setError("Unable to delete employee.");
    }
  };

  // SUBMIT LEAVE APPLICATION
  const submitLeave = async (event) => {
    event.preventDefault();

    try {
      await axios.post(`${API}/api/leaves`, leaveForm);

      setLeaveForm({
        employee_name: "",
        leave_type: "Casual",
        start_date: "",
        end_date: "",
        reason: ""
      });

      setShowLeaveForm(false);
      await fetchLeaves();
    } catch (error) {
      setError("Unable to submit leave request.");
    }
  };

  const submitAttendance = async (e) => {
  e.preventDefault();

  try {
    await axios.post(`${API}/api/attendance`, attendanceForm);

    setAttendanceForm({
      employee_name: "",
      date: "",
      status: "Present"
    });

    setShowAttendanceForm(false);

    fetchAttendance();
    fetchAttendanceSummary();

    setError("");
  } catch (error) {
    setError(
      error.response?.data?.detail || "Unable to mark attendance."
    );
  }
};

// EDIT ATTENDANCE
const editAttendance = (record) => {
  setAttendanceForm({
    employee_name: record.employee_name,
    date: record.date,
    status: record.status
  });

  setEditingAttendanceId(record.id);
  setShowAttendanceForm(true);
};

// UPDATE ATTENDANCE
const updateAttendance = async () => {
  try {
    await axios.put(
      `${API}/api/attendance/${editingAttendanceId}`,
      attendanceForm
    );

    setShowAttendanceForm(false);
    setEditingAttendanceId(null);

    setAttendanceForm({
      employee_name: "",
      date: "",
      status: "Present"
    });

    fetchAttendance();
    fetchAttendanceSummary();

    alert("Attendance updated successfully!");
  } catch (error) {
    console.error("Error updating attendance:", error);
    alert("Failed to update attendance.");
  }
};
// DELETE ATTENDANCE
const deleteAttendance = async (id) => {
  if (!window.confirm("Are you sure you want to delete this attendance record?")) {
    return;
  }

  try {
    await axios.delete(`${API}/api/attendance/${id}`);

    await fetchAttendance();
    await fetchAttendanceSummary();

    alert("Attendance deleted successfully!");
  } catch (error) {
    console.error("Error deleting attendance:", error);
    alert("Failed to delete attendance.");
  }
};
  // APPROVE OR REJECT LEAVE
  const updateLeaveStatus = async (id, status) => {
    try {
      await axios.put(
        `${API}/api/leaves/${id}/status?status=${status}`
      );

      await fetchLeaves();
    } catch (error) {
      setError("Unable to update leave status.");
    }
  };

  // OPEN POLICY FORM
  const openPolicyForm = () => {
    setPolicyForm({
      title: "",
      category: "Workplace",
      description: ""
    });

    setShowPolicyForm(true);
  };

  // ADD HR POLICY
  const submitPolicy = async (event) => {
    event.preventDefault();

    try {
      await axios.post(`${API}/api/policies`, policyForm);

      setShowPolicyForm(false);

      setPolicyForm({
        title: "",
        category: "Workplace",
        description: ""
      });

      await fetchPolicies();
      setError("");
    } catch (error) {
      setError("Unable to save HR policy.");
    }
  };

  // DELETE HR POLICY
  const deletePolicy = async (id) => {
    if (!window.confirm("Are you sure you want to delete this policy?")) {
      return;
    }

    try {
      await axios.delete(`${API}/api/policies/${id}`);
      await fetchPolicies();
      setError("");
    } catch (error) {
      setError("Unable to delete HR policy.");
    }
  };

// SEND MESSAGE TO EVA

const sendMessage = async (event, quickMessage = null) => {
  if (event) event.preventDefault();

  const userMessage = (quickMessage || chatMessage).trim();

  if (!userMessage || chatLoading) return;

  // Create or reuse chat session
  const sessionId = activeChatId || Date.now();

  setActiveChatId(sessionId);

  const updatedMessages = [
    ...chatHistory,
    { sender: "user", text: userMessage }
  ];

  setChatHistory(updatedMessages);

  // Save user message
  setChatSessions((previous) => {
    const existingSession = previous.find(
      (session) => session.id === sessionId
    );

    if (existingSession) {
      return previous.map((session) =>
        session.id === sessionId
          ? {
              ...session,
              messages: updatedMessages,
              updatedAt: new Date().toISOString()
            }
          : session
      );
    }

    return [
      {
        id: sessionId,
        title: userMessage.slice(0, 40),
        messages: updatedMessages,
        updatedAt: new Date().toISOString()
      },
      ...previous
    ];
  });

  setChatMessage("");
  setChatLoading(true);

  try {
    const response = await axios.post(`${API}/api/chat`, {
      message: userMessage,
      history: chatHistory.map((chat) => ({
        role: chat.sender === "user" ? "user" : "assistant",
        content: chat.text
      }))
    });

    const finalMessages = [
      ...updatedMessages,
      { sender: "bot", text: response.data.reply }
    ];

    setChatHistory(finalMessages);

    // Save assistant response
    setChatSessions((previous) =>
      previous.map((session) =>
        session.id === sessionId
          ? {
              ...session,
              messages: finalMessages,
              updatedAt: new Date().toISOString()
            }
          : session
      )
    );

  } catch (error) {
    console.error("EVA Chat Error:", error);

    const errorMessages = [
      ...updatedMessages,
      {
        sender: "bot",
        text: "Unable to connect to the HR server. Please try again."
      }
    ];

    setChatHistory(errorMessages);

    setChatSessions((previous) =>
      previous.map((session) =>
        session.id === sessionId
          ? { ...session, messages: errorMessages }
          : session
      )
    );

  } finally {
    setChatLoading(false);
  }
};

// FILTER ATTENDANCE BY DATE
const filteredAttendance = attendance.filter((record) => {
  return (
    attendanceDateFilter === "" ||
    record.date === attendanceDateFilter
  );
});

// CALCULATE FILTERED ATTENDANCE SUMMARY
const filteredAttendanceSummary = {
  total_records: filteredAttendance.length,
  present: filteredAttendance.filter(
    (record) => record.status.toLowerCase() === "present"
  ).length,
  absent: filteredAttendance.filter(
    (record) => record.status.toLowerCase() === "absent"
  ).length
};
  // SEARCH HR POLICIES
  const filteredPolicies = policies.filter((policy) => {
    const search = policySearch.toLowerCase();

    return (
      policy.title.toLowerCase().includes(search) ||
      policy.category.toLowerCase().includes(search) ||
      policy.description.toLowerCase().includes(search)
    );
  });

  // CHECKING AUTHENTICATION
if (authChecking) {
  return (
    <div className="login-page">
      <p>Checking authentication...</p>
    </div>
  );
}


// LOGIN PAGE
if (!isLoggedIn) {
  return (
    <div className="login-page">
      <form
        className="login-card"
        onSubmit={showRegister ? handleRegister : handleLogin}
      >
        <h1>✦ EVA HR Portal</h1>
        <p>
          {showRegister
            ? "Create your EVA account"
            : "Sign in to continue"}
        </p>

        <label>Username</label>
        <input
          type="text"
          value={showRegister ? registerData.username : loginData.username}
          onChange={(e) =>
            showRegister
              ? setRegisterData({ ...registerData, username: e.target.value })
              : setLoginData({ ...loginData, username: e.target.value })
          }
          required
        />

        {showRegister && (
          <>
            <label>Email</label>
            <input
              type="email"
              value={registerData.email}
              onChange={(e) =>
                setRegisterData({ ...registerData, email: e.target.value })
              }
              required
            />
          </>
        )}

        <label>Password</label>
        <input
          type="password"
          value={showRegister ? registerData.password : loginData.password}
          onChange={(e) =>
            showRegister
              ? setRegisterData({ ...registerData, password: e.target.value })
              : setLoginData({ ...loginData, password: e.target.value })
          }
          required
        />

        {(loginError || registerError) && (
          <p className="login-error">
            {showRegister ? registerError : loginError}
          </p>
        )}

        <button
          type="submit"
          disabled={showRegister ? registerLoading : loginLoading}
        >
          {showRegister
            ? registerLoading ? "Creating account..." : "Create Account"
            : loginLoading ? "Signing in..." : "Login"}
        </button>

        <p>
          {showRegister
            ? "Already have an account?"
            : "New to EVA?"}
        </p>

        <button
          type="button"
          onClick={() => {
            setShowRegister(!showRegister);
            setLoginError("");
            setRegisterError("");
          }}
        >
          {showRegister ? "Back to Login" : "Create Account"}
        </button>
      </form>
    </div>
  );
}

// MAIN APPLICATION
return (
  <div className="app">

    {/* SIDEBAR */}
    <aside className="sidebar">

      <h2 className="logo">✦ EVA HR</h2>

      <nav className="sidebar-menu">

  {menu.map((menuItem) => (
    <button
      key={menuItem.name}
      className={`menu-item ${active === menuItem.name ? "active" : ""}`}
      onClick={() => setActive(menuItem.name)}
    >
      {menuItem.name}
    </button>
  ))}

</nav>

      <button
        className="menu-item logout-button"
        onClick={handleLogout}
      >
        Logout
      </button>

    </aside>

    {/* MAIN CONTENT */}
    <main className="main">

        {/* TOP HEADER */}
        <header className="topbar">

          <button className="mobile-menu">
            <Menu />
          </button>

          <div>
            <strong>Welcome to EVA 👋</strong>
            <p>Your Employee Virtual Assistant</p>
          </div>

          <div className="top-actions">
            <Search />
            <Bell />
            <div className="avatar">KR</div>
          </div>

        </header>

        <section className="content">

          <h1>{active}</h1>

          <p className="subtitle">
            Manage your workplace from one place.
          </p>

          {/* DASHBOARD */}
          {active === "Dashboard" && (
            <div className="stats">

              <div className="stat-card">
                <span>Total Employees</span>
                <h2>{employees.length}</h2>
                <small>Registered employees</small>
              </div>

              <div className="stat-card">
                <span>Present Today</span>
                <h2>108</h2>
                <small>Demo attendance value</small>
              </div>

              <div className="stat-card">
                <span>Pending Leaves</span>
                <h2>
                  {
                    leaves.filter(
                      (leave) => leave.status === "Pending"
                    ).length
                  }
                </h2>
                <small>Awaiting approval</small>
              </div>

              <div className="stat-card">
                <span>Total Leave Requests</span>
                <h2>{leaves.length}</h2>
                <small>Registered requests</small>
              </div>

            </div>
          )}


{/* EMPLOYEE MANAGEMENT */}
{active === "Employees" && (
  <div className="panel">

    <div className="employee-heading">
      <div>
        <h3>Employee Directory</h3>
        <p>{employees.length} registered employees</p>
      </div>

      {currentUser?.role === "Admin" && (
        <button className="add-button" onClick={openAddForm}>
          <Plus size={17} />
          Add Employee
        </button>
      )}
    </div>

    {error && <p>{error}</p>}

    <div className="table-container">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Employee Name</th>
            <th>Department</th>
            <th>Job Role</th>
            {currentUser?.role === "Admin" && <th>Actions</th>}
          </tr>
        </thead>

        <tbody>
          {employees.map((employee) => (
            <tr key={employee.id}>
              <td>{employee.id}</td>
              <td>{employee.name}</td>
              <td>{employee.department}</td>
              <td>{employee.role}</td>

              {currentUser?.role === "Admin" && (
                <td>
                  <button
                    className="icon-button"
                    onClick={() => openEditForm(employee)}
                    title="Edit Employee"
                  >
                    <Pencil size={16} />
                  </button>

                  <button
                    className="icon-button delete"
                    onClick={() => deleteEmployee(employee.id)}
                    title="Delete Employee"
                  >
                    <Trash2 size={16} />
                  </button>
                </td>
              )}
            </tr>
          ))}

          {employees.length === 0 && (
            <tr>
              <td
                colSpan={currentUser?.role === "Admin" ? 5 : 4}
                style={{ textAlign: "center" }}
              >
                No employees found.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>

    {/* EMPLOYEE FORM */}
    {showForm && currentUser?.role === "Admin" && (
      <div className="modal-overlay">
        <form className="employee-form" onSubmit={handleSubmit}>

          <div className="form-heading">
            <h3>{editingId ? "Edit Employee" : "Add Employee"}</h3>

            <button
              type="button"
              onClick={() => setShowForm(false)}
            >
              <X />
            </button>
          </div>

          <label>Employee Name</label>
          <input
            required
            value={form.name}
            onChange={(e) =>
              setForm({ ...form, name: e.target.value })
            }
            placeholder="Enter employee name"
          />

          <label>Department</label>
          <input
            required
            value={form.department}
            onChange={(e) =>
              setForm({ ...form, department: e.target.value })
            }
            placeholder="Enter department"
          />

          <label>Job Role</label>
          <input
            required
            value={form.role}
            onChange={(e) =>
              setForm({ ...form, role: e.target.value })
            }
            placeholder="Enter job role"
          />

          <button className="add-button" type="submit">
            {editingId ? "Update Employee" : "Save Employee"}
          </button>

        </form>
      </div>
    )}

  </div>
)}





{/* PAYROLL MANAGEMENT */}
{active === "Payroll" && (
  <div className="panel">

    <div className="employee-heading">
      <div>
        <h3>Payroll Management</h3>
        <p>Manage employee salaries and payroll records.</p>
      </div>

      {currentUser?.role === "Admin" && (
        <button
          className="add-button"
          onClick={() => setShowPayrollForm(!showPayrollForm)}
        >
          <Plus size={17} />
          Add Payroll
        </button>
      )}
    </div>

    {/* PAYROLL FORM */}
    {showPayrollForm && currentUser?.role === "Admin" && (
      <form onSubmit={handleAddPayroll} className="form-container">

        <h3>Add Employee Payroll</h3>

        <div className="form-grid">

          <input
            type="text"
            placeholder="Employee Name"
            value={payrollData.employee_name}
            onChange={(e) =>
              setPayrollData({
                ...payrollData,
                employee_name: e.target.value
              })
            }
            required
          />

          <select
            value={payrollData.month}
            onChange={(e) =>
              setPayrollData({
                ...payrollData,
                month: e.target.value
              })
            }
          >
            {[
              "January", "February", "March", "April",
              "May", "June", "July", "August",
              "September", "October", "November", "December"
            ].map((month) => (
              <option key={month} value={month}>{month}</option>
            ))}
          </select>

          <input
            type="number"
            placeholder="Year"
            value={payrollData.year}
            onChange={(e) =>
              setPayrollData({
                ...payrollData,
                year: e.target.value
              })
            }
            required
          />

          <input
            type="number"
            placeholder="Basic Salary"
            value={payrollData.basic_salary}
            onChange={(e) =>
              setPayrollData({
                ...payrollData,
                basic_salary: e.target.value
              })
            }
            required
          />

          <input
            type="number"
            placeholder="HRA"
            value={payrollData.hra}
            onChange={(e) =>
              setPayrollData({
                ...payrollData,
                hra: e.target.value
              })
            }
          />

          <input
            type="number"
            placeholder="Allowances"
            value={payrollData.allowances}
            onChange={(e) =>
              setPayrollData({
                ...payrollData,
                allowances: e.target.value
              })
            }
          />

          <input
            type="number"
            placeholder="Deductions"
            value={payrollData.deductions}
            onChange={(e) =>
              setPayrollData({
                ...payrollData,
                deductions: e.target.value
              })
            }
          />

        </div>

        <div className="form-actions">
          <button type="submit" className="add-button">
            Save Payroll
          </button>

          <button
            type="button"
            className="cancel-button"
            onClick={() => setShowPayrollForm(false)}
          >
            Cancel
          </button>
        </div>

      </form>
    )}

    {/* PAYROLL RECORDS */}
    <div className="table-container">

      <table>
        <thead>
          <tr>
            <th>Employee</th>
            <th>Month</th>
            <th>Year</th>
            <th>Basic Salary</th>
            <th>HRA</th>
            <th>Allowances</th>
            <th>Deductions</th>
            <th>Gross Salary</th>
            <th>Net Salary</th>
            <th>Status</th>
          </tr>
        </thead>

        <tbody>
          {payroll.length > 0 ? (
            payroll.map((item) => (
              <tr key={item.id}>
                <td>{item.employee_name}</td>
                <td>{item.month}</td>
                <td>{item.year}</td>
                <td>₹{item.basic_salary}</td>
                <td>₹{item.hra}</td>
                <td>₹{item.allowances}</td>
                <td>₹{item.deductions}</td>
                <td>₹{item.gross_salary}</td>
                <td>₹{item.net_salary}</td>
                <td>{item.status}</td>
              </tr>
            ))
          ) : (
            <tr>
              <td colSpan="10" style={{ textAlign: "center" }}>
                No payroll records found.
              </td>
            </tr>
          )}
        </tbody>
      </table>

    </div>

  </div>
)}



          {/* LEAVE MANAGEMENT */}
          {active === "Leave Management" && (
            <div className="panel">

              <div className="employee-heading">

                <div>
                  <h3>Leave Requests</h3>
                  <p>
                    {leaves.length} total leave applications
                  </p>
                </div>

                <button
                  className="add-button"
                  onClick={() => setShowLeaveForm(true)}
                >
                  <Plus size={17} />
                  Apply Leave
                </button>

              </div>

              {error && <p>{error}</p>}

              <div className="table-container">

                <table>
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Employee</th>
                      <th>Leave Type</th>
                      <th>Start Date</th>
                      <th>End Date</th>
                      <th>Reason</th>
                      <th>Status</th>
                      <th>Actions</th>
                    </tr>
                  </thead>

                  <tbody>
                    {leaves.map((leave) => (
                      <tr key={leave.id}>

                        <td>{leave.id}</td>
                        <td>{leave.employee_name}</td>
                        <td>{leave.leave_type}</td>
                        <td>{leave.start_date}</td>
                        <td>{leave.end_date}</td>
                        <td>{leave.reason}</td>

                        <td>
                          <span
                            className={`leave-status ${leave.status.toLowerCase()}`}
                          >
                            {leave.status}
                          </span>
                        </td>

                        <td>
  {currentUser?.role === "Admin" &&
    leave.status === "Pending" && (
      <>
        <button
          className="icon-button"
          title="Approve"
          onClick={() =>
            updateLeaveStatus(leave.id, "Approved")
          }
        >
          <Check size={16} />
        </button>

        <button
          className="icon-button delete"
          title="Reject"
          onClick={() =>
            updateLeaveStatus(leave.id, "Rejected")
          }
        >
          <Ban size={16} />
        </button>
      </>
    )}
</td>

                      </tr>
                    ))}

                    {leaves.length === 0 && (
                      <tr>
                        <td colSpan="8">
                          No leave requests found.
                        </td>
                      </tr>
                    )}

                  </tbody>
                </table>

              </div>

              {/* LEAVE APPLICATION FORM */}
              {showLeaveForm && (
                <div className="modal-overlay">

                  <form
                    className="employee-form"
                    onSubmit={submitLeave}
                  >

                    <div className="form-heading">
                      <h3>Apply for Leave</h3>

                      <button
                        type="button"
                        onClick={() =>
                          setShowLeaveForm(false)
                        }
                      >
                        <X />
                      </button>
                    </div>

                    <label>Employee Name</label>

                    <select
                      required
                      value={leaveForm.employee_name}
                      onChange={(e) =>
                        setLeaveForm({
                          ...leaveForm,
                          employee_name: e.target.value
                        })
                      }
                    >
                      <option value="">
                        Select Employee
                      </option>

                      {employees.map((employee) => (
                        <option
                          key={employee.id}
                          value={employee.name}
                        >
                          {employee.name}
                        </option>
                      ))}
                    </select>

                    <label>Leave Type</label>

                    <select
                      value={leaveForm.leave_type}
                      onChange={(e) =>
                        setLeaveForm({
                          ...leaveForm,
                          leave_type: e.target.value
                        })
                      }
                    >
                      <option>Casual</option>
                      <option>Sick</option>
                      <option>Earned</option>
                    </select>

                    <label>Start Date</label>

                    <input
                      type="date"
                      required
                      value={leaveForm.start_date}
                      onChange={(e) =>
                        setLeaveForm({
                          ...leaveForm,
                          start_date: e.target.value
                        })
                      }
                    />

                    <label>End Date</label>

                    <input
                      type="date"
                      required
                      min={leaveForm.start_date || undefined}
                      value={leaveForm.end_date}
                      onChange={(e) =>
                        setLeaveForm({
                          ...leaveForm,
                          end_date: e.target.value
                        })
                      }
                    />

                    <label>Reason</label>

                    <input
                      required
                      value={leaveForm.reason}
                      onChange={(e) =>
                        setLeaveForm({
                          ...leaveForm,
                          reason: e.target.value
                        })
                      }
                      placeholder="Enter reason"
                    />

                    <button
                      className="add-button"
                      type="submit"
                    >
                      Submit Leave Request
                    </button>

                  </form>

                </div>
              )}

            </div>
          )}
{/* ATTENDANCE MANAGEMENT */}
{active === "Attendance Management" && (
  <div className="content-section">

    <div className="section-header">
      <div>
        <h2>Attendance Management</h2>
        <p>Track and manage employee attendance.</p>
      </div>

     <button
  className="primary-btn"
  onClick={() => {
    setEditingAttendanceId(null);
    setAttendanceForm({
      employee_name: "",
      date: "",
      status: "Present"
    });
    setShowAttendanceForm(!showAttendanceForm);
  }}
>
  <Plus size={18} />
  Mark Attendance
</button>
    </div>

    {/* ATTENDANCE SUMMARY */}
    <div className="stats-grid">

      <div className="stat-card">
        <h3>Total Records</h3>
        <h2>{filteredAttendanceSummary.total_records}</h2>
      </div>

      <div className="stat-card">
        <h3>Present</h3>
        <h2>{filteredAttendanceSummary.present}</h2>
      </div>

      <div className="stat-card">
        <h3>Absent</h3>
       <h2>{filteredAttendanceSummary.absent}</h2>
      </div>

    </div>

    {/* MARK ATTENDANCE FORM */}
    {showAttendanceForm && (
      <form
  className="form-card"
  onSubmit={(e) => {
    e.preventDefault();
    editingAttendanceId ? updateAttendance() : submitAttendance(e);
  }}
>
  <h3>
    {editingAttendanceId ? "Edit Employee Attendance" : "Mark Employee Attendance"}
  </h3>

        <label>Employee Name</label>
        <select
          value={attendanceForm.employee_name}
          onChange={(e) =>
            setAttendanceForm({
              ...attendanceForm,
              employee_name: e.target.value
            })
          }
          required
        >
          <option value="">Select Employee</option>

          {employees.map((employee) => (
            <option key={employee.id} value={employee.name}>
              {employee.name}
            </option>
          ))}
        </select>

        <label>Date</label>
        <input
          type="date"
          value={attendanceForm.date}
          onChange={(e) =>
            setAttendanceForm({
              ...attendanceForm,
              date: e.target.value
            })
          }
          required
        />

        <label>Status</label>
        <select
          value={attendanceForm.status}
          onChange={(e) =>
            setAttendanceForm({
              ...attendanceForm,
              status: e.target.value
            })
          }
        >
          <option value="Present">Present</option>
          <option value="Absent">Absent</option>
        </select>

        <button type="submit" className="primary-btn">
  {editingAttendanceId ? "Update Attendance" : "Save Attendance"}
</button>

      </form>
    )}

    {/* ATTENDANCE TABLE */}
    <div className="table-container">
  <div className="filter-container">
  <label>Filter by Date:</label>

  <input
    type="date"
    value={attendanceDateFilter}
    onChange={(e) => setAttendanceDateFilter(e.target.value)}
  />

  <button
    type="button"
    onClick={() => setAttendanceDateFilter("")}
  >
    Clear Filter
  </button>
</div>
      <h3>Attendance Records</h3>

      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Employee Name</th>
            <th>Date</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>

        <tbody>
  {attendance
    .filter((record) =>
      attendanceDateFilter === "" ||
      record.date === attendanceDateFilter
    )
    .map((record) => (
      <tr key={record.id}>
        <td>{record.id}</td>
        <td>{record.employee_name}</td>
        <td>{record.date}</td>
        <td>
          <span className={`status ${record.status.toLowerCase()}`}>
            {record.status}
          </span>
        </td>
        <td>
          <button
            className="icon-button"
            title="Edit Attendance"
            onClick={() => editAttendance(record)}
          >
            <Pencil size={16} />
          </button>

          <button
            className="icon-button delete"
            title="Delete Attendance"
            onClick={() => deleteAttendance(record.id)}
          >
            <Trash2 size={16} />
          </button>
        </td>
      </tr>
    ))}

  {attendance.filter((record) =>
    attendanceDateFilter === "" ||
    record.date === attendanceDateFilter
  ).length === 0 && (
    <tr>
      <td colSpan="5">No attendance records found.</td>
    </tr>
  )}
</tbody>
      </table>

    </div>

  </div>
)}

{/* HR POLICIES */}
{active === "HR Policies" && (
  <div className="panel">

    <div className="employee-heading">
      <div>
        <h3>HR Policy Management</h3>
        <p>{policies.length} registered policies</p>
      </div>

      {currentUser?.role === "Admin" && (
        <button
          className="add-button"
          onClick={openPolicyForm}
        >
          <Plus size={17} />
          Add Policy
        </button>
      )}
    </div>

    {/* POLICY SEARCH */}
    <div className="policy-search">
      <Search size={18} />
      <input
        type="text"
        placeholder="Search policies by title, category or description..."
        value={policySearch}
        onChange={(e) => setPolicySearch(e.target.value)}
      />
    </div>

    {error && <p>{error}</p>}

    {/* POLICY TABLE */}
    <div className="table-container">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Policy Title</th>
            <th>Category</th>
            <th>Description</th>
            {currentUser?.role === "Admin" && (
              <th>Actions</th>
            )}
          </tr>
        </thead>

        <tbody>
          {filteredPolicies.map((policy) => (
            <tr key={policy.id}>
              <td>{policy.id}</td>
              <td>{policy.title}</td>
              <td>{policy.category}</td>
              <td>{policy.description}</td>

              {currentUser?.role === "Admin" && (
                <td>
                  <button
                    className="icon-button delete"
                    title="Delete Policy"
                    onClick={() => deletePolicy(policy.id)}
                  >
                    <Trash2 size={16} />
                  </button>
                </td>
              )}
            </tr>
          ))}

          {filteredPolicies.length === 0 && (
            <tr>
              <td
                colSpan={currentUser?.role === "Admin" ? 5 : 4}
                style={{ textAlign: "center" }}
              >
                No HR policies found.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>

    {/* ADD POLICY FORM */}
    {showPolicyForm && currentUser?.role === "Admin" && (
      <div className="modal-overlay">
        <form
          className="employee-form"
          onSubmit={submitPolicy}
        >
          <div className="form-heading">
            <h3>Add HR Policy</h3>

            <button
              type="button"
              onClick={() => setShowPolicyForm(false)}
            >
              <X />
            </button>
          </div>

          <label>Policy Title</label>
          <input
            type="text"
            required
            value={policyForm.title}
            onChange={(e) =>
              setPolicyForm({
                ...policyForm,
                title: e.target.value
              })
            }
            placeholder="Enter policy title"
          />

          <label>Policy Category</label>
          <select
            required
            value={policyForm.category}
            onChange={(e) =>
              setPolicyForm({
                ...policyForm,
                category: e.target.value
              })
            }
          >
            <option value="Workplace">Workplace</option>
            <option value="Attendance">Attendance</option>
            <option value="Leave">Leave</option>
            <option value="Employee Conduct">Employee Conduct</option>
            <option value="Compensation">Compensation</option>
            <option value="Security">Security</option>
          </select>

          <label>Policy Description</label>
          <textarea
            required
            rows="4"
            value={policyForm.description}
            onChange={(e) =>
              setPolicyForm({
                ...policyForm,
                description: e.target.value
              })
            }
            placeholder="Enter policy details"
          />

          <button
            className="add-button"
            type="submit"
          >
            Save Policy
          </button>
        </form>
      </div>
    )}

  </div>
)}

{/* RECRUITMENT MANAGEMENT */}
{active === "Recruitment" && (
  <div className="panel">

    <div className="employee-heading recruitment-heading">
      <div>
        <h3>Recruitment Management</h3>
        <p>Manage job openings and candidate applications.</p>
      </div>

      <button
        className="add-button"
        onClick={() => setShowJobForm(!showJobForm)}
      >
        <Plus size={17} />
        Add Job
      </button>
    </div>

    {/* ADD JOB FORM */}
    {showJobForm && (
      <form
  className="recruitment-form"
  onSubmit={editingJobId ? handleUpdateJob : handleAddJob}
>

        <input
          placeholder="Job Title"
          value={jobData.job_title}
          onChange={(e) =>
            setJobData({ ...jobData, job_title: e.target.value })
          }
          required
        />

        <input
          placeholder="Department"
          value={jobData.department}
          onChange={(e) =>
            setJobData({ ...jobData, department: e.target.value })
          }
          required
        />

        <input
          placeholder="Location"
          value={jobData.location}
          onChange={(e) =>
            setJobData({ ...jobData, location: e.target.value })
          }
          required
        />

        <select
          value={jobData.employment_type}
          onChange={(e) =>
            setJobData({ ...jobData, employment_type: e.target.value })
          }
        >
          <option>Full-time</option>
          <option>Part-time</option>
          <option>Internship</option>
          <option>Contract</option>
        </select>

        <textarea
          placeholder="Job Description"
          value={jobData.description}
          onChange={(e) =>
            setJobData({ ...jobData, description: e.target.value })
          }
          required
        />

        <input
          type="number"
          min="1"
          placeholder="Number of Openings"
          value={jobData.openings}
          onChange={(e) =>
            setJobData({ ...jobData, openings: e.target.value })
          }
          required
        />

        <button type="submit" className="add-button">
          {editingJobId ? "Update Job" : "Save Job"}
        </button>

      </form>
    )}


{/* RECRUITMENT SUMMARY */}
<div className="stats-grid recruitment-stats">

  <div className="stat-card recruitment-stat jobs-stat">
    <h3>Total Job Openings</h3>
    <h2>{jobs.length}</h2>
    <span>Available Positions</span>
  </div>

  <div className="stat-card recruitment-stat candidates-stat">
    <h3>Total Candidates</h3>
    <h2>{applications.length}</h2>
    <span>Applications Received</span>
  </div>

  <div className="stat-card recruitment-stat shortlisted-stat">
    <h3>Shortlisted</h3>
    <h2>{applications.filter(a => a.status === "Shortlisted").length}</h2>
    <span>Under Consideration</span>
  </div>

  <div className="stat-card recruitment-stat selected-stat">
    <h3>Selected</h3>
    <h2>{applications.filter(a => a.status === "Selected").length}</h2>
    <span>Successful Candidates</span>
  </div>

</div>

    {/* JOB OPENINGS */}
    <h3>Job Openings ({jobs.length})</h3>

    {jobs.map((job) => (
      <div key={job.id} className="job-card">
        <h4>{job.job_title}</h4>
        <p>Department: {job.department}</p>
        <p>Location: {job.location}</p>
        <p>Employment: {job.employment_type}</p>
        <p>Openings: {job.openings}</p>
        <p>Status: {job.status}</p>
        <p>{job.description}</p>
        <button
  className="add-button"
  onClick={() => handleEditJob(job)}
>
  Edit Job
</button>

<button
  className="delete-button"
  onClick={() => handleDeleteJob(job.id)}
>
  Delete Job
</button>
      </div>
    ))}

    {/* CANDIDATE APPLICATIONS */}
    <h3>Candidate Applications ({applications.length})</h3>

    {applications.map((application) => (
      <div key={application.id} className="application-card">
        <h4>{application.candidate_name}</h4>
        <p>Email: {application.email}</p>
        <p>Phone: {application.phone}</p>
        <p>Job ID: {application.job_id}</p>
        <p>Applied Date: {application.applied_date}</p>

        <label>Application Status:</label>

        <select
  className={`status-select status-${application.status.toLowerCase()}`}
  value={application.status}
          onChange={(e) =>
            handleUpdateApplicationStatus(
              application.id,
              e.target.value
            )
          }
        >
          <option value="Applied">Applied</option>
          <option value="Shortlisted">Shortlisted</option>
          <option value="Interview">Interview</option>
          <option value="Selected">Selected</option>
          <option value="Rejected">Rejected</option>
                </select>

        <button
          className="delete-button"
          onClick={() => handleDeleteApplication(application.id)}
        >
          Delete Candidate
        </button>

      </div>
    ))}

  </div>
)}

{/* AI ASSISTANT */}
{active === "AI Assistant" && (
  <div className="panel">
    <div className="employee-heading">
      <div>
        <h3>✦ EVA AI Assistant</h3>
        <p>Your intelligent HR support assistant.</p>
      </div>
    </div>

    <div className="ai-chat-container">

<div className="ai-chat-header">
  <div className="ai-avatar">✦</div>

  <div>
    <h3>EVA Assistant</h3>
    <span>Online · HR Support</span>
  </div>

  <button
    className="new-chat-button"
    onClick={() => {
      setActiveChatId(null);
      setChatHistory([]);
      setChatMessage("");
      setShowChatHistory(false);
    }}
  >
    <Plus size={16} />
    New Chat
  </button>

  <button
    className="new-chat-button"
    onClick={() => setShowChatHistory((previous) => !previous)}
  >
    Chat History
  </button>
</div>
{showChatHistory && (
  <div className="chat-history-panel">
    <h4>Previous Conversations</h4>
    <input
  type="text"
  className="chat-history-search"
  placeholder="Search conversations..."
  value={chatSearch}
  onChange={(e) => setChatSearch(e.target.value)}
/>

    {chatSessions.length === 0 ? (
      <p>No saved conversations yet.</p>
    ) : (
      chatSessions
      .slice()
.sort(
  (a, b) =>
    new Date(b.updatedAt || 0) - new Date(a.updatedAt || 0)
)
  .filter((session) =>
    session.title.toLowerCase().includes(chatSearch.toLowerCase()) ||
    (session.messages || []).some((message) =>
      message.text?.toLowerCase().includes(chatSearch.toLowerCase())
    )
  )
  .map((session) => (
        <div className="chat-history-row" key={session.id}>
          <button
  className="rename-chat-button"
  onClick={() => renameChatSession(session.id)}
  title="Rename conversation"
>
  <Pencil size={16} />
</button>
  <button
    className={`chat-history-item ${
  activeChatId === session.id ? "active-chat-item" : ""
}`}
    onClick={() => {
      setChatHistory(session.messages || []);
      setActiveChatId(session.id);
      setChatMessage("");
      setShowChatHistory(false);
    }}
  >
    <div className="chat-history-details">
  <span className="chat-history-title">
    {session.title}
  </span>

  <span className="chat-history-time">
    {session.updatedAt
      ? new Date(session.updatedAt).toLocaleString()
      : "No date available"}
  </span>
</div>
  </button>

  <button
    className="delete-chat-button"
    onClick={() => deleteChatSession(session.id)}
    title="Delete conversation"
  >
    <Trash2 size={16} />
  </button>
</div>
      ))
    )}
  </div>
)}
      <div className="ai-chat-messages">

  <div className="ai-message bot">
    Hello! 👋 I am EVA, your HR assistant.
    How can I help you today?
  </div>
{chatHistory.length === 0 && (
  <div className="quick-replies">
    <button onClick={() => sendMessage(null, "Show all employees")}>
      Show all employees
    </button>

    <button onClick={() => sendMessage(null, "Check leave status")}>
      Check leave status
    </button>

    <button onClick={() => sendMessage(null, "Show attendance summary")}>
      Show attendance summary
    </button>

    <button onClick={() => sendMessage(null, "List HR policies")}>
      List HR policies
    </button>
  </div>
)}
  {chatHistory.map((message, index) => (
    <div
      key={index}
      className={`ai-message ${message.sender}`}
    >
      {message.text}
    </div>
  ))}

  {chatLoading && (
  <div className="ai-message bot eva-typing">
    <span>EVA is typing</span>
    <span className="typing-dots">
      <span>.</span>
      <span>.</span>
      <span>.</span>
    </span>
  </div>
)}
</div>

      <form className="ai-chat-input" onSubmit={sendMessage}>
  <input
    type="text"
    placeholder="Ask EVA anything about HR..."
    value={chatMessage}
    onChange={(e) => setChatMessage(e.target.value)}
  />

  <button type="submit" disabled={chatLoading}>
    Send
  </button>
</form>
    </div>
  </div>
)}

{/* SETTINGS */}
{active === "Settings" && (
  <div className="panel">
    <h3>Settings</h3>
    <p>Manage your EVA HR Portal settings.</p>
  </div>
)}


        </section>

      </main>

    </div>
  );
}

export default App;
