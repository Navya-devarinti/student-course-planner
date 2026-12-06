import { useState, useEffect } from "react";
import "./App.css";

function App() {
  const [isLogin, setIsLogin] = useState(true);

  const [isLoggedIn, setIsLoggedIn] = useState(
    !!localStorage.getItem("access_token"),
  );
  const [coordinatorUniversities, setCoordinatorUniversities] = useState([]);
  const [policyUniversityId, setPolicyUniversityId] = useState("");
  const [policyProgramId, setPolicyProgramId] = useState("");
  const [policyName, setPolicyName] = useState("");
  const [policyValue, setPolicyValue] = useState("");
  const [policyDescription, setPolicyDescription] = useState("");
  const [universityPolicies, setUniversityPolicies] = useState([]);
  const [policyMessage, setPolicyMessage] = useState("");
  const [policyError, setPolicyError] = useState("");
  const [coordinatorUniversityError, setCoordinatorUniversityError] =
    useState("");
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [pendingUniversities, setPendingUniversities] = useState([]);
  const [showPendingUniversities, setShowPendingUniversities] = useState(false);
  const [adminError, setAdminError] = useState("");

  const [role, setRole] = useState("student");

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const [showUniversityForm, setShowUniversityForm] = useState(false);

  const [universityName, setUniversityName] = useState("");
  const [showProgramManagement, setShowProgramManagement] = useState(false);
  const [showDocumentUpload, setShowDocumentUpload] = useState(false);
  const [documentUniversityId, setDocumentUniversityId] = useState("");
  const [documentProgramId, setDocumentProgramId] = useState("");
  const [documentType, setDocumentType] = useState("degree_requirements");
  const [documentFile, setDocumentFile] = useState(null);
  const [documentUploadMessage, setDocumentUploadMessage] = useState("");
  const [documentUploadError, setDocumentUploadError] = useState("");
  const [documentUploading, setDocumentUploading] = useState(false);
  const [universityDocuments, setUniversityDocuments] = useState([]);
  const [documentListError, setDocumentListError] = useState("");
  const [approvingDocumentId, setApprovingDocumentId] = useState(null);
  const [universityPrograms, setUniversityPrograms] = useState([]);
  const [programListError, setProgramListError] = useState("");
  const [programs, setPrograms] = useState([]);
  const [programName, setProgramName] = useState("");
  const [degreeType, setDegreeType] = useState("");
  const [totalCredits, setTotalCredits] = useState("");
  const [selectedUniversityId, setSelectedUniversityId] = useState("");
  const [selectedCourseUniversityId, setSelectedCourseUniversityId] =
    useState("");
  const [programMessage, setProgramMessage] = useState("");
  const [programError, setProgramError] = useState("");
  const [courses, setCourses] = useState([]);
  const [courseCode, setCourseCode] = useState("");
  const [courseName, setCourseName] = useState("");
  const [courseCredits, setCourseCredits] = useState("");
  const [courseDescription, setCourseDescription] = useState("");
  const [courseMessage, setCourseMessage] = useState("");
  const [courseError, setCourseError] = useState("");
  const [selectedProgramId, setSelectedProgramId] = useState({});

  const [selectedCourseId, setSelectedCourseId] = useState("");
  const [selectedRequiredCourseId, setSelectedRequiredCourseId] = useState("");
  const [minimumGrade, setMinimumGrade] = useState("");
  const [prerequisites, setPrerequisites] = useState([]);
  // Student Dashboard
  const [studentProfile, setStudentProfile] = useState(null);
  const [requirements, setRequirements] = useState(null);
  const [requirementsError, setRequirementsError] = useState("");
  const [degreeProgress, setDegreeProgress] = useState(null);
  const [degreeProgressError, setDegreeProgressError] = useState("");
  const [completedCourses, setCompletedCourses] = useState([]);
  const [studentCourses, setStudentCourses] = useState([]);
  const [studentDashboardMessage, setStudentDashboardMessage] = useState("");
  const [studentDashboardError, setStudentDashboardError] = useState("");
  const [inProgressCourses, setInProgressCourses] = useState([]);
    // Student Profile Setup
  const [studentProfileNotFound, setStudentProfileNotFound] = useState(false);
  const [studentUniversities, setStudentUniversities] = useState([]);
  const [studentPrograms, setStudentPrograms] = useState([]);
  const [selectedStudentUniversityId, setSelectedStudentUniversityId] =
    useState("");
  const [selectedStudentProgramId, setSelectedStudentProgramId] =
    useState("");
  const [studentProfileSetupError, setStudentProfileSetupError] = useState("");
  const [studentProfileSetupMessage, setStudentProfileSetupMessage] =
    useState("");
  const [isCreatingStudentProfile, setIsCreatingStudentProfile] =
    useState(false);
  // Study Plan
  const [showStudyPlan, setShowStudyPlan] = useState(false);
  const [planStrategy, setPlanStrategy] = useState("fastest");
  const [maxCreditsPerSemester, setMaxCreditsPerSemester] = useState("");
  const [startTerm, setStartTerm] = useState("");
  const [startYear, setStartYear] = useState("");
  const [studyPlan, setStudyPlan] = useState([]);
  const [studyPlanMessage, setStudyPlanMessage] = useState("");
  const [studyPlanError, setStudyPlanError] = useState("");
  const [isGeneratingPlan, setIsGeneratingPlan] = useState(false);
  const [savedPlans, setSavedPlans] = useState([]);
  const [savedPlansError, setSavedPlansError] = useState("");
  const [savedPlansMessage, setSavedPlansMessage] = useState("");
  const [isLoadingSavedPlans, setIsLoadingSavedPlans] = useState(false);
  const [inProgressCourseId, setInProgressCourseId] = useState("");
  const [inProgressCourseSemester, setInProgressCourseSemester] = useState("");
  const [inProgressCourseYear, setInProgressCourseYear] = useState("");
  const [completedCourseId, setCompletedCourseId] = useState("");
  const [completedCourseGrade, setCompletedCourseGrade] = useState("");
  const [completedCourseSemester, setCompletedCourseSemester] = useState("");
  const [completedCourseYear, setCompletedCourseYear] = useState("");

  const [prerequisiteMessage, setPrerequisiteMessage] = useState("");
  const [prerequisiteError, setPrerequisiteError] = useState("");
  const [offeringUniversityId, setOfferingUniversityId] = useState("");
  const [selectedOfferingCourseId, setSelectedOfferingCourseId] = useState("");
  const [offeringTerm, setOfferingTerm] = useState("");
  const [offeringAcademicYear, setOfferingAcademicYear] = useState("");
  const [offeringAvailable, setOfferingAvailable] = useState(true);
  const [courseOfferings, setCourseOfferings] = useState([]);
  const [offeringMessage, setOfferingMessage] = useState("");
  const [offeringError, setOfferingError] = useState("");
  const [universityLocation, setUniversityLocation] = useState("");
  const [universityWebsite, setUniversityWebsite] = useState("");

  const [universityMessage, setUniversityMessage] = useState("");
  const loadCoordinatorUniversities = async () => {
    setCoordinatorUniversityError("");

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        "http://localhost:8000/coordinator/universities",
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setCoordinatorUniversityError(
          data.detail || "Failed to load universities.",
        );
        return;
      }

      setCoordinatorUniversities(data);
    } catch (err) {
      setCoordinatorUniversityError("Cannot connect to the backend.");
    }
  };
  const loadUniversityPrograms = async (universityId) => {
    setProgramListError("");
    setUniversityPrograms([]);

    const token = localStorage.getItem("access_token");

    if (!token) {
      setProgramListError("You are not logged in.");
      return;
    }

    try {
      const response = await fetch(
        `http://localhost:8000/programs/university/${universityId}`,
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setProgramListError(data.detail || "Failed to load programs.");
        return;
      }

      setUniversityPrograms(data);
    } catch (err) {
      setProgramListError("Cannot connect to the backend.");
    }
  };
  const loadUniversityDocuments = async (universityId) => {
    setDocumentListError("");

    const token = localStorage.getItem("access_token");

    if (!token) {
      setDocumentListError("You are not logged in.");
      return;
    }

    try {
      const response = await fetch(
        `http://localhost:8000/documents/university/${universityId}`,
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setDocumentListError(data.detail || "Failed to load documents.");
        return;
      }

      setUniversityDocuments(data);
    } catch (err) {
      setDocumentListError("Cannot connect to the backend.");
    }
  };
  const approveDocument = async (documentId) => {
    const token = localStorage.getItem("access_token");

    if (!token) {
      setDocumentListError("You are not logged in.");
      return;
    }

    setApprovingDocumentId(documentId);
    setDocumentListError("");

    try {
      const response = await fetch(
        `http://localhost:8000/documents/${documentId}/approve`,
        {
          method: "POST",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setDocumentListError(data.detail || "Failed to approve document.");
        return;
      }

      setUniversityDocuments((previousDocuments) =>
        previousDocuments.map((document) =>
          document.id === documentId
            ? {
                ...document,
                approval_status: "approved",
              }
            : document,
        ),
      );
    } catch (err) {
      setDocumentListError("Cannot connect to the backend.");
    } finally {
      setApprovingDocumentId(null);
    }
  };
  const uploadAcademicDocument = async () => {
    setDocumentUploadMessage("");
    setDocumentUploadError("");

    if (!documentUniversityId) {
      setDocumentUploadError("Please select a university.");
      return;
    }

    if (!documentFile) {
      setDocumentUploadError("Please select a file.");
      return;
    }

    const token = localStorage.getItem("access_token");

    if (!token) {
      setDocumentUploadError("You are not logged in.");
      return;
    }

    const formData = new FormData();

    formData.append("university_id", documentUniversityId);
    formData.append("document_type", documentType);

    if (documentProgramId) {
      formData.append("program_id", documentProgramId);
    }

    formData.append("file", documentFile);

    setDocumentUploading(true);

    try {
      const response = await fetch("http://localhost:8000/documents/upload", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        setDocumentUploadError(data.detail || "Failed to upload document.");
        return;
      }

      setDocumentUploadMessage(
        `Document "${documentFile.name}" uploaded successfully.`,
      );

      setDocumentFile(null);
      setDocumentProgramId("");
    } catch (err) {
      setDocumentUploadError("Cannot connect to the backend.");
    } finally {
      setDocumentUploading(false);
    }
  };
  const [universityError, setUniversityError] = useState("");
  const loadSavedPlans = async () => {
    setSavedPlansError("");
    setIsLoadingSavedPlans(true);

    const token = localStorage.getItem("access_token");

    if (!token) {
      setSavedPlansError("You are not logged in.");
      setIsLoadingSavedPlans(false);
      return;
    }

    try {
      const response = await fetch("http://localhost:8000/planner/saved", {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to load saved plans.");
      }

      setSavedPlans(data.plans || []);
    } catch (err) {
      setSavedPlansError(
        err.message || "Cannot connect to the backend."
      );
    } finally {
      setIsLoadingSavedPlans(false);
    }
  };

  const deleteSavedPlan = async (planId) => {
    setSavedPlansError("");
    setSavedPlansMessage("");

    const token = localStorage.getItem("access_token");

    if (!token) {
      setSavedPlansError("You are not logged in.");
      return;
    }

    try {
      const response = await fetch(
        `http://localhost:8000/planner/saved/${planId}`,
        {
          method: "DELETE",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to delete study plan.");
      }

      setSavedPlansMessage("Study plan deleted successfully.");
      await loadSavedPlans();
    } catch (err) {
      setSavedPlansError(err.message || "Cannot connect to the backend.");
    }
  };

  const generateStudyPlan = async () => {
    setStudyPlanMessage("");
    setStudyPlanError("");
    setStudyPlan([]);
    setIsGeneratingPlan(true);

    const token = localStorage.getItem("access_token");

    if (!token) {
      setStudyPlanError("You are not logged in.");
      setIsGeneratingPlan(false);
      return;
    }

    try {
      const response = await fetch("http://localhost:8000/planner/generate", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          strategy: planStrategy,
          max_credits_per_semester: Number(maxCreditsPerSemester) || 9,
          start_term: startTerm,
          start_year: Number(startYear),
        }),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Failed to generate study plan.");
      }

      setStudyPlan(data.semesters);

      setStudyPlanMessage("Study plan generated successfully.");
      await loadSavedPlans();
    } catch (err) {
      setStudyPlanError(
        err.message ||
          "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    } finally {
      setIsGeneratingPlan(false);
    }
  };
  const handleSubmit = async (event) => {
    event.preventDefault();

    setMessage("");
    setError("");

    const endpoint = isLogin
      ? "http://localhost:8000/auth/login"
      : "http://localhost:8000/auth/register";

    const requestBody = isLogin
      ? {
          email,
          password,
        }
      : {
          full_name: fullName,
          email,
          password,
          role,
        };

    try {
      const response = await fetch(endpoint, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(requestBody),
      });

      const data = await response.json();

      if (!response.ok) {
        setError(data.detail || "Something went wrong.");
        return;
      }

      if (isLogin) {
        localStorage.setItem("access_token", data.access_token);
        localStorage.setItem("user_name", data.full_name);
        localStorage.setItem("user_email", data.email);
        localStorage.setItem("user_role", data.role);

        setIsLoggedIn(true);
      } else {
        setMessage(
          role === "coordinator"
            ? "Coordinator registration successful! You can now log in."
            : "Student registration successful! You can now log in.",
        );

        setIsLogin(true);
        setFullName("");
        setPassword("");
        setRole("student");
      }
    } catch (err) {
      setError("Cannot connect to the backend. Make sure FastAPI is running.");
    }
  };

  const handleUniversitySubmit = async (event) => {
    event.preventDefault();

    setUniversityMessage("");
    setUniversityError("");

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch("http://localhost:8000/universities/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          name: universityName,
          location: universityLocation,
          website: universityWebsite || null,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        setUniversityError(data.detail || "Failed to register university.");
        return;
      }

      setUniversityMessage(
        "University registration submitted successfully. It is now pending admin approval.",
      );

      setUniversityName("");
      setUniversityLocation("");
      setUniversityWebsite("");
    } catch (err) {
      setUniversityError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };
  const loadPrograms = async (universityId) => {
    setProgramError("");
    setProgramMessage("");

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        `http://localhost:8000/programs/university/${universityId}`,
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setProgramError(data.detail || "Failed to load programs.");
        return;
      }

      setPrograms(data);
    } catch (err) {
      setProgramError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };

  const handleProgramSubmit = async (event) => {
    event.preventDefault();

    setProgramMessage("");
    setProgramError("");

    if (!selectedUniversityId) {
      setProgramError("Please select a university.");
      return;
    }

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch("http://localhost:8000/programs/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          name: programName,
          degree_type: degreeType,
          total_credits: Number(totalCredits),
          university_id: Number(selectedUniversityId),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        setProgramError(data.detail || "Failed to create program.");
        return;
      }

      setProgramMessage("Program created successfully.");

      setProgramName("");
      setDegreeType("");
      setTotalCredits("");

      await loadPrograms(selectedUniversityId);
    } catch (err) {
      setProgramError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };
  const loadCourses = async (universityId) => {
    setCourseError("");
    setCourseMessage("");

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        `http://localhost:8000/courses/university/${universityId}`,
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setCourseError(data.detail || "Failed to load courses.");
        return;
      }

      setCourses(data);
    } catch (err) {
      setCourseError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };

  const loadPrerequisiteCourses = async () => {
    if (!selectedCourseUniversityId) {
      setCourses([]);
      return;
    }

    await loadCourses(selectedCourseUniversityId);
  };
  const handleCourseSubmit = async (event) => {
    event.preventDefault();

    setCourseMessage("");
    setCourseError("");

    if (!selectedCourseUniversityId) {
      setCourseError("Please enter a university ID.");
      return;
    }

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch("http://localhost:8000/courses/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          code: courseCode,
          name: courseName,
          credits: Number(courseCredits),
          description: courseDescription || null,
          university_id: Number(selectedCourseUniversityId),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        setCourseError(data.detail || "Failed to create course.");
        return;
      }

      setCourseMessage("Course created successfully.");

      setCourseCode("");
      setCourseName("");
      setCourseCredits("");
      setCourseDescription("");

      await loadCourses(selectedCourseUniversityId);
    } catch (err) {
      setCourseError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };

  const loadPrerequisites = async (courseId) => {
    setPrerequisiteError("");
    setPrerequisiteMessage("");
    setPrerequisites([]);

    if (!courseId) {
      return;
    }

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        `http://localhost:8000/prerequisites/course/${courseId}`,
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setPrerequisiteError(data.detail || "Failed to load prerequisites.");
        return;
      }

      setPrerequisites(data);
    } catch (err) {
      setPrerequisiteError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };
  const handleAddPrerequisite = async (event) => {
    event.preventDefault();

    setPrerequisiteMessage("");
    setPrerequisiteError("");

    if (!selectedCourseId) {
      setPrerequisiteError("Please select a course.");
      return;
    }

    if (!selectedRequiredCourseId) {
      setPrerequisiteError("Please select a required course.");
      return;
    }

    if (selectedCourseId === selectedRequiredCourseId) {
      setPrerequisiteError("A course cannot be its own prerequisite.");
      return;
    }

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch("http://localhost:8000/prerequisites/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          course_id: Number(selectedCourseId),
          required_course_id: Number(selectedRequiredCourseId),
          minimum_grade: minimumGrade || null,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        setPrerequisiteError(data.detail || "Failed to create prerequisite.");
        return;
      }

      setPrerequisiteMessage("Prerequisite added successfully.");

      setMinimumGrade("");

      await loadPrerequisites(selectedCourseId);
    } catch (err) {
      setPrerequisiteError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };

  const handleAddCourseToProgram = async (courseId) => {
    setCourseMessage("");
    setCourseError("");

    const programId = selectedProgramId[courseId];

    if (!programId) {
      setCourseError("Please enter a program ID for this course.");
      return;
    }

    const course = courses.find((item) => item.id === courseId);

    if (!course) {
      setCourseError("Course not found.");
      return;
    }

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        `http://localhost:8000/courses/${course.id}/programs/${programId}`,
        {
          method: "POST",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setCourseError(data.detail || "Failed to add course to program.");
        return;
      }

      setCourseMessage(
        `${course.code} added to program ${programId} successfully.`,
      );
    } catch (err) {
      setCourseError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };

  const loadCourseOfferings = async (universityId) => {
    if (!universityId) {
      setCourseOfferings([]);
      return;
    }

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        `http://localhost:8000/course-offerings/university/${universityId}`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setOfferingError(data.detail || "Failed to load course offerings.");
        return;
      }

      setCourseOfferings(data);
    } catch (err) {
      setOfferingError("Cannot connect to the backend.");
    }
  };
  const loadUniversityPolicies = async (universityId) => {
    if (!universityId) {
      setUniversityPolicies([]);
      return;
    }
    const token = localStorage.getItem("access_token");

    try {
      setPolicyError("");

      const response = await fetch(
        `http://localhost:8000/policies/university/${universityId}`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to load university policies.");
      }

      setUniversityPolicies(data);
    } catch (error) {
      setUniversityPolicies([]);
      setPolicyError(error.message);
    }
  };

  const handleCreatePolicy = async (event) => {
    event.preventDefault();

    setPolicyMessage("");
    setPolicyError("");

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch("http://localhost:8000/policies/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          university_id: Number(policyUniversityId),
          program_id: policyProgramId ? Number(policyProgramId) : null,
          policy_name: policyName,
          policy_value: policyValue,
          description: policyDescription || null,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        const errorMessage =
          typeof data.detail === "string"
            ? data.detail
            : JSON.stringify(data.detail);

        throw new Error(errorMessage || "Failed to create policy.");
      }

      setPolicyMessage("Policy created successfully.");
      setPolicyName("");
      setPolicyValue("");
      setPolicyDescription("");

      await loadUniversityPolicies(policyUniversityId);
    } catch (error) {
      setPolicyError(error.message);
    }
  };
  const handleCreateCourseOffering = async () => {
    setOfferingMessage("");
    setOfferingError("");

    if (!offeringUniversityId) {
      setOfferingError("Please enter a university ID.");
      return;
    }

    if (!selectedOfferingCourseId) {
      setOfferingError("Please select a course.");
      return;
    }

    const token = localStorage.getItem("access_token");

    const params = new URLSearchParams({
      course_id: selectedOfferingCourseId,
      term: offeringTerm,
      academic_year: offeringAcademicYear,
      is_available: offeringAvailable,
    });

    try {
      const response = await fetch(
        `http://localhost:8000/course-offerings/?${params.toString()}`,
        {
          method: "POST",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setOfferingError(data.detail || "Failed to create course offering.");
        return;
      }

      setOfferingMessage(
        `${data.course_code} offered in ${data.term} ${data.academic_year} successfully.`,
      );

      await loadCourseOfferings(offeringUniversityId);
    } catch (err) {
      setOfferingError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("user_name");
    localStorage.removeItem("user_email");
    localStorage.removeItem("user_role");

    setIsLoggedIn(false);
    setEmail("");
    setPassword("");
    setShowUniversityForm(false);
    setShowPendingUniversities(false);
    setPendingUniversities([]);
  };

  const loadPendingUniversities = async () => {
    setAdminError("");

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        "http://localhost:8000/admin/universities/pending",
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setAdminError(data.detail || "Failed to load pending universities.");
        return;
      }

      setPendingUniversities(data);
      setShowPendingUniversities(true);
    } catch (err) {
      setAdminError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };

  const approveUniversity = async (universityId) => {
    setAdminError("");

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        `http://localhost:8000/admin/universities/${universityId}/approve`,
        {
          method: "PUT",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setAdminError(data.detail || "Failed to approve university.");
        return;
      }

      setPendingUniversities((universities) =>
        universities.filter((university) => university.id !== universityId),
      );

      alert("University approved successfully.");
    } catch (err) {
      setAdminError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };

  const rejectUniversity = async (universityId) => {
    setAdminError("");

    const reason = window.prompt(
      "Enter a reason for rejecting this university:",
    );

    if (reason === null) {
      return;
    }

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        `http://localhost:8000/admin/universities/${universityId}/reject`,
        {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            rejection_reason: reason,
          }),
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setAdminError(data.detail || "Failed to reject university.");
        return;
      }

      setPendingUniversities((universities) =>
        universities.filter((university) => university.id !== universityId),
      );

      alert("University rejected.");
    } catch (err) {
      setAdminError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };
  
    // Load approved universities for student profile setup
  const loadStudentUniversities = async () => {
    setStudentProfileSetupError("");

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch("http://localhost:8000/universities/", {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      const data = await response.json();

      if (!response.ok) {
        setStudentProfileSetupError(
          data.detail || "Failed to load universities.",
        );
        return;
      }

      setStudentUniversities(data);
    } catch (err) {
      setStudentProfileSetupError("Cannot connect to the backend.");
    }
  };

  // Load programs for the selected university
  const loadStudentPrograms = async (universityId) => {
    setStudentPrograms([]);
    setSelectedStudentProgramId("");
    setStudentProfileSetupError("");

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        `http://localhost:8000/programs/university/${universityId}`,
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setStudentProfileSetupError(
          data.detail || "Failed to load programs.",
        );
        return;
      }

      setStudentPrograms(data);
    } catch (err) {
      setStudentProfileSetupError("Cannot connect to the backend.");
    }
  };
  // Student Dashboard functions go HERE

  const loadStudentProfile = async () => {
    setStudentDashboardError("");

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch("http://localhost:8000/students/profile", {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      const data = await response.json();

      if (!response.ok) {
        if (response.status === 404) {
          setStudentProfile(null);
          setStudentProfileNotFound(true);
          setStudentDashboardError("");
          await loadStudentUniversities();
        } else {
          setStudentDashboardError(
            data.detail || "Failed to load student profile.",
          );
        }
        return;
      }

      setStudentProfileNotFound(false);
      setStudentProfile(data);
    } catch (err) {
      setStudentDashboardError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };

  const handleCreateStudentProfile = async () => {
    setStudentProfileSetupError("");
    setStudentProfileSetupMessage("");

    if (!selectedStudentUniversityId || !selectedStudentProgramId) {
      setStudentProfileSetupError(
        "Please select both a university and a program.",
      );
      return;
    }

    setIsCreatingStudentProfile(true);

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch("http://localhost:8000/students/profile", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          university_id: Number(selectedStudentUniversityId),
          program_id: Number(selectedStudentProgramId),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        setStudentProfileSetupError(
          data.detail || "Failed to create student profile.",
        );
        return;
      }

      setStudentProfile(data);
      setStudentProfileNotFound(false);
      setStudentProfileSetupMessage(
        "Your academic profile was created successfully!",
      );
      setStudentProfileSetupError("");

      loadCompletedCourses();
      loadInProgressCourses();
    } catch (err) {
      setStudentProfileSetupError("Cannot connect to the backend.");
    } finally {
      setIsCreatingStudentProfile(false);
    }
  };

  const loadStudentRequirements = async (programId) => {
    setRequirementsError("");

    const token = localStorage.getItem("access_token");

    if (!token) {
      setRequirementsError("You are not logged in.");
      return;
    }

    try {
      const response = await fetch(
        `http://localhost:8000/requirements/program/${programId}`,
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to load degree requirements.");
      }

      setRequirements(data);
    } catch (err) {
      setRequirementsError(
        err.message || "Failed to load degree requirements.",
      );
    }
  };

  const loadStudentCourses = async (universityId) => {
    setStudentDashboardError("");

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        `http://localhost:8000/courses/university/${universityId}`,
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setStudentDashboardError(data.detail || "Failed to load courses.");
        return;
      }

      setStudentCourses(data);
    } catch (err) {
      setStudentDashboardError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };
  const loadStudentDegreeProgress = async () => {
    setDegreeProgressError("");

    const token = localStorage.getItem("access_token");

    if (!token) {
      setDegreeProgressError("You are not logged in.");
      return;
    }

    try {
      const response = await fetch(
        "http://localhost:8000/requirements/progress",
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Failed to load degree progress.",
        );
      }

      setDegreeProgress(data);
    } catch (err) {
      setDegreeProgressError(
        err.message || "Failed to load degree progress.",
      );
    }
  };
  const loadCompletedCourses = async () => {
    setStudentDashboardError("");

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        "http://localhost:8000/students/completed-courses",
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setStudentDashboardError(
          data.detail || "Failed to load completed courses.",
        );
        return;
      }

      setCompletedCourses(data);
    } catch (err) {
      setStudentDashboardError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };

  const loadInProgressCourses = async () => {
    setStudentDashboardError("");

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        "http://localhost:8000/students/in-progress-courses",
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setStudentDashboardError(
          data.detail || "Failed to load in-progress courses.",
        );
        return;
      }

      setInProgressCourses(data);
    } catch (err) {
      setStudentDashboardError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };
  const handleInProgressCourseSubmit = async (event) => {
    event.preventDefault();

    setStudentDashboardMessage("");
    setStudentDashboardError("");

    if (!inProgressCourseId) {
      setStudentDashboardError("Please select a course.");
      return;
    }

    if (!inProgressCourseSemester) {
      setStudentDashboardError("Please select a semester.");
      return;
    }

    if (!inProgressCourseYear) {
      setStudentDashboardError("Please enter the academic year.");
      return;
    }

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        "http://localhost:8000/students/in-progress-courses",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            course_id: Number(inProgressCourseId),
            semester: inProgressCourseSemester,
            academic_year: Number(inProgressCourseYear),
          }),
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setStudentDashboardError(
          data.detail || "Failed to add in-progress course.",
        );
        return;
      }

      setStudentDashboardMessage(
        `${data.course_code} added to in-progress courses.`,
      );

      setInProgressCourseId("");
      setInProgressCourseSemester("");
      setInProgressCourseYear("");

      loadInProgressCourses();
    } catch (err) {
      setStudentDashboardError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };

  const handleCompletedCourseSubmit = async (event) => {
    event.preventDefault();

    setStudentDashboardMessage("");
    setStudentDashboardError("");

    if (!completedCourseId) {
      setStudentDashboardError("Please select a course.");
      return;
    }

    const token = localStorage.getItem("access_token");

    try {
      const response = await fetch(
        "http://localhost:8000/students/completed-courses",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            course_id: Number(completedCourseId),
            grade: completedCourseGrade || null,
            semester: completedCourseSemester || null,
            academic_year: completedCourseYear
              ? Number(completedCourseYear)
              : null,
          }),
        },
      );

      const data = await response.json();

      if (!response.ok) {
        setStudentDashboardError(
          data.detail || "Failed to add completed course.",
        );
        return;
      }

      setStudentDashboardMessage(
        `${data.course_code} added to completed courses.`,
      );

      setCompletedCourseId("");
      setCompletedCourseGrade("");
      setCompletedCourseSemester("");
      setCompletedCourseYear("");

      loadCompletedCourses();
    } catch (err) {
      setStudentDashboardError(
        "Cannot connect to the backend. Make sure FastAPI is running.",
      );
    }
  };

  useEffect(() => {
    if (isLoggedIn && localStorage.getItem("user_role") === "student") {
      loadStudentProfile();
      loadCompletedCourses();
      loadInProgressCourses();
      loadSavedPlans();
    }
  }, [isLoggedIn]);

  useEffect(() => {
    if (isLoggedIn && localStorage.getItem("user_role") === "coordinator") {
      loadCoordinatorUniversities();
    }
  }, [isLoggedIn]);

  useEffect(() => {
    if (studentProfile && studentProfile.university_id) {
      loadStudentCourses(studentProfile.university_id);
    }

    if (studentProfile?.program_id) {
      loadStudentRequirements(studentProfile.program_id);
      loadStudentDegreeProgress();
    }
  }, [studentProfile]);

  if (isLoggedIn) {
    const userName = localStorage.getItem("user_name") || "Student";

    const userRole = localStorage.getItem("user_role") || "student";

    /*
     * ============================
     * PLATFORM ADMIN DASHBOARD
     * ============================
     */
    if (userRole === "platform_admin") {
      return (
        <div className="dashboard">
          <nav className="navbar">
            <div className="brand">🎓 Student Course Planner</div>

            <div className="nav-right">
              <span className="user-role">Platform Admin</span>

              <button className="logout-button" onClick={handleLogout}>
                Logout
              </button>
            </div>
          </nav>

          <main className="dashboard-content">
            <div className="welcome-section">
              <h1>Platform Admin Dashboard</h1>

              <p>
                Review and manage university registrations submitted by
                coordinators.
              </p>
            </div>

            <div className="dashboard-card">
              <div className="card-icon">🏫</div>

              <h2>University Approvals</h2>

              <p>
                View pending university registrations and approve or reject
                them.
              </p>

              <button className="card-button" onClick={loadPendingUniversities}>
                Review Universities
              </button>
            </div>

            {adminError && <div className="error-message">{adminError}</div>}

            {showPendingUniversities && (
              <div className="dashboard-card" style={{ marginTop: "25px" }}>
                <h2>Pending Universities</h2>

                {pendingUniversities.length === 0 ? (
                  <p>
                    There are currently no pending university registrations.
                  </p>
                ) : (
                  <div>
                    {pendingUniversities.map((university) => (
                      <div
                        key={university.id}
                        style={{
                          border: "1px solid #ddd",
                          borderRadius: "10px",
                          padding: "20px",
                          marginTop: "15px",
                        }}
                      >
                        <h3>{university.name}</h3>

                        <p>
                          <strong>Location:</strong> {university.location}
                        </p>

                        <p>
                          <strong>Website:</strong>{" "}
                          {university.website || "Not provided"}
                        </p>

                        <p>
                          <strong>Status:</strong> {university.approval_status}
                        </p>

                        <div
                          style={{
                            display: "flex",
                            gap: "10px",
                            marginTop: "15px",
                          }}
                        >
                          <button
                            className="card-button"
                            onClick={() => approveUniversity(university.id)}
                          >
                            Approve
                          </button>

                          <button
                            className="card-button"
                            onClick={() => rejectUniversity(university.id)}
                          >
                            Reject
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </main>
        </div>
      );
    }

    /*
     * ============================
     * COORDINATOR UNIVERSITY FORM
     * ============================
     */
    if (userRole === "coordinator" && showUniversityForm) {
      return (
        <div className="dashboard">
          <nav className="navbar">
            <div className="brand">🎓 Student Course Planner</div>

            <div className="nav-right">
              <span className="user-role">University Coordinator</span>

              <button className="logout-button" onClick={handleLogout}>
                Logout
              </button>
            </div>
          </nav>

          <main className="dashboard-content">
            <div className="welcome-section">
              <h1>Register University</h1>

              <p>Submit your university for platform admin approval.</p>
            </div>

            <div className="dashboard-card university-form-card">
              <form onSubmit={handleUniversitySubmit}>
                <div className="form-group">
                  <label>University Name</label>

                  <input
                    type="text"
                    value={universityName}
                    onChange={(event) => setUniversityName(event.target.value)}
                    placeholder="Enter university name"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Location</label>

                  <input
                    type="text"
                    value={universityLocation}
                    onChange={(event) =>
                      setUniversityLocation(event.target.value)
                    }
                    placeholder="City, State"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>University Website</label>

                  <input
                    type="url"
                    value={universityWebsite}
                    onChange={(event) =>
                      setUniversityWebsite(event.target.value)
                    }
                    placeholder="https://www.example.edu"
                  />
                </div>

                <div className="form-actions">
                  <button type="submit" className="submit-button">
                    Submit University
                  </button>

                  <button
                    type="button"
                    className="card-button"
                    onClick={() => {
                      setShowUniversityForm(false);
                      setUniversityMessage("");
                      setUniversityError("");
                    }}
                  >
                    Cancel
                  </button>
                </div>

                {universityMessage && (
                  <div className="success-message">{universityMessage}</div>
                )}

                {universityError && (
                  <div className="error-message">{universityError}</div>
                )}
              </form>
            </div>
          </main>
        </div>
      );
    }

    /*
     * ============================
     * STUDENT DASHBOARD
     * ============================
     */
    if (userRole === "student") {
      return (
        <div className="dashboard">
          <nav className="navbar">
            <div className="brand">🎓 Student Course Planner</div>

            <div className="nav-right">
              <span className="user-role">Student</span>

              <button className="logout-button" onClick={handleLogout}>
                Logout
              </button>
            </div>
          </nav>

          <main className="dashboard-content">
            <div className="welcome-section">
              <h1>Student Dashboard</h1>

              <p>Manage your academic history and prepare your course plan.</p>
            </div>

            {studentDashboardMessage && (
              <div className="success-message">{studentDashboardMessage}</div>
            )}

            {studentDashboardError && (
              <div className="error-message">{studentDashboardError}</div>
            )}

            <div className="dashboard-card">
              <h2>My Academic Profile</h2>

              {studentProfile ? (
                <div className="info-grid">
                  <div>
                    <strong>University ID</strong>
                    <p>{studentProfile.university_id}</p>
                  </div>

                  <div>
                    <strong>Program ID</strong>
                    <p>{studentProfile.program_id}</p>
                  </div>

                  <div>
                    <strong>Status</strong>
                    <p>{studentProfile.enrollment_status}</p>
                  </div>
                </div>
              ) : studentProfileNotFound ? (
                <div>
                  <p>Please select your university and academic program to get started.</p>

                  <div className="form-group">
                    <label>Select University</label>
                    <select
                      value={selectedStudentUniversityId}
                      onChange={(event) => {
                        const universityId = event.target.value;
                        setSelectedStudentUniversityId(universityId);
                        setStudentPrograms([]);
                        setSelectedStudentProgramId("");

                        if (universityId) {
                          loadStudentPrograms(universityId);
                        }
                      }}
                    >
                      <option value="">Choose your university</option>
                      {studentUniversities.map((university) => (
                        <option key={university.id} value={university.id}>
                          {university.name}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="form-group">
                    <label>Select Program</label>
                    <select
                      value={selectedStudentProgramId}
                      onChange={(event) =>
                        setSelectedStudentProgramId(event.target.value)
                      }
                      disabled={!selectedStudentUniversityId || studentPrograms.length === 0}
                    >
                      <option value="">Choose your program</option>
                      {studentPrograms.map((program) => (
                        <option key={program.id} value={program.id}>
                          {program.name} ({program.degree_type})
                        </option>
                      ))}
                    </select>
                  </div>

                  {studentProfileSetupError && (
                    <div className="error-message">
                      {studentProfileSetupError}
                    </div>
                  )}

                  {studentProfileSetupMessage && (
                    <div className="success-message">
                      {studentProfileSetupMessage}
                    </div>
                  )}

                  <button
                    type="button"
                    className="submit-button"
                    onClick={handleCreateStudentProfile}
                    disabled={isCreatingStudentProfile}
                  >
                    {isCreatingStudentProfile
                      ? "Creating Profile..."
                      : "Create Academic Profile"}
                  </button>
                </div>
              ) : (
                <p>Loading student profile...</p>
              )}
            </div>

            <div className="dashboard-card">
              <h2>Completed Courses</h2>

              {completedCourses.length === 0 ? (
                <p>No completed courses have been added yet.</p>
              ) : (
                <div className="course-list">
                  {completedCourses.map((course) => (
                    <div key={course.id} className="course-card">
                      <h3>
                        {course.course_code} - {course.course_name}
                      </h3>

                      <p>
                        <strong>Credits:</strong> {course.credits}
                      </p>

                      <p>
                        <strong>Grade:</strong> {course.grade || "Not provided"}
                      </p>

                      <p>
                        <strong>Semester:</strong>{" "}
                        {course.semester || "Not provided"}
                      </p>

                      <p>
                        <strong>Academic Year:</strong>{" "}
                        {course.academic_year || "Not provided"}
                      </p>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="dashboard-card">
              <h2>In-Progress Courses</h2>

              {inProgressCourses.length === 0 ? (
                <p>No in-progress courses have been added yet.</p>
              ) : (
                <div className="course-list">
                  {inProgressCourses.map((course) => (
                    <div key={course.id} className="course-card">
                      <h3>
                        {course.course_code} - {course.course_name}
                      </h3>

                      <p>
                        <strong>Credits:</strong> {course.credits}
                      </p>

                      <p>
                        <strong>Semester:</strong> {course.semester}
                      </p>

                      <p>
                        <strong>Academic Year:</strong> {course.academic_year}
                      </p>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="dashboard-card">
              <h2>Add In-Progress Course</h2>

              <form onSubmit={handleInProgressCourseSubmit}>
                <div className="form-group">
                  <label>Course</label>

                  <select
                    value={inProgressCourseId}
                    onChange={(event) =>
                      setInProgressCourseId(event.target.value)
                    }
                    required
                  >
                    <option value="">Select a course</option>

                    {studentCourses.map((course) => (
                      <option key={course.id} value={course.id}>
                        {course.code} - {course.name}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="form-group">
                  <label>Semester</label>

                  <select
                    value={inProgressCourseSemester}
                    onChange={(event) =>
                      setInProgressCourseSemester(event.target.value)
                    }
                    required
                  >
                    <option value="">Select semester</option>

                    <option value="Spring">Spring</option>

                    <option value="Summer">Summer</option>

                    <option value="Fall">Fall</option>

                    <option value="Winter">Winter</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Academic Year</label>

                  <input
                    type="number"
                    value={inProgressCourseYear}
                    onChange={(event) =>
                      setInProgressCourseYear(event.target.value)
                    }
                    placeholder="e.g. 2027"
                    min="2000"
                    max="2100"
                    required
                  />
                </div>

                <button type="submit" className="primary-button">
                  Add In-Progress Course
                </button>
              </form>
            </div>
            <div className="dashboard-card">
              <h2>Add Completed Course</h2>

              <form onSubmit={handleCompletedCourseSubmit}>
                <div className="form-group">
                  <label>Course</label>

                  <select
                    value={completedCourseId}
                    onChange={(event) =>
                      setCompletedCourseId(event.target.value)
                    }
                    required
                  >
                    <option value="">Select a course</option>

                    {studentCourses.map((course) => (
                      <option key={course.id} value={course.id}>
                        {course.code} - {course.name}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="form-group">
                  <label>Grade</label>

                  <input
                    type="text"
                    value={completedCourseGrade}
                    onChange={(event) =>
                      setCompletedCourseGrade(event.target.value)
                    }
                    placeholder="e.g. A"
                    maxLength={10}
                  />
                </div>

                <div className="form-group">
                  <label>Semester</label>

                  <select
                    value={completedCourseSemester}
                    onChange={(event) =>
                      setCompletedCourseSemester(event.target.value)
                    }
                  >
                    <option value="">Select semester</option>
                    <option value="Spring">Spring</option>
                    <option value="Summer">Summer</option>
                    <option value="Fall">Fall</option>
                    <option value="Winter">Winter</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Academic Year</label>

                  <input
                    type="number"
                    value={completedCourseYear}
                    onChange={(event) =>
                      setCompletedCourseYear(event.target.value)
                    }
                    placeholder="e.g. 2026"
                    min="2000"
                    max="2100"
                  />
                </div>

                <button type="submit" className="primary-button">
                  Add Completed Course
                </button>
              </form>
            </div>
            
            <div className="dashboard-card">
              <h2>Degree Progress</h2>

              {degreeProgressError && (
                <p className="error-message">{degreeProgressError}</p>
              )}

              {!degreeProgress && !degreeProgressError && (
                <p>Loading degree progress...</p>
              )}

              {degreeProgress && (
                <div className="requirements-section">
                  <h3>{degreeProgress.program_name}</h3>

                  <h2>
                    {Math.round(
                      ((degreeProgress.completed_credits +
                        degreeProgress.in_progress_credits) /
                        degreeProgress.total_required_credits) * 100
                     )}% Complete
                  </h2>

                  <p>
                    {degreeProgress.completed_credits +
                      degreeProgress.in_progress_credits} of{" "}
                    {degreeProgress.total_required_credits} credits
                  </p>

                  <progress
                    value={
                      degreeProgress.completed_credits +
                      degreeProgress.in_progress_credits
                  }
                  max={degreeProgress.total_required_credits}
                  style={{ width: "100%", height: "16px" }}
                />

                <p>
                  <strong>Completed:</strong>{" "}
                  {degreeProgress.completed_credits} credits
                </p>

                <p>
                  <strong>In Progress:</strong>{" "}
                  {degreeProgress.in_progress_credits} credits
                </p>

                <p>
                  <strong>Remaining:</strong>{" "}
                  {degreeProgress.remaining_credits} credits
                </p>

                {degreeProgress.categories.map((category) => (
                  <div
                    key={category.category}
                    className="requirement-category"
                  >
                    <h4>{category.category}</h4>

                    <p>
                      Required: {category.required_credits} credits
                    </p>

                    <p>
                      Completed: {category.completed_credits} credits
                    </p>

                    <p>
                      In Progress: {category.in_progress_credits} credits
                    </p>

                    <p>
                      Remaining: {category.remaining_credits} credits
                    </p>

                    {category.missing_course_options > 0 && (
                      <p className="error-message">
                        Additional course options needed:{" "}
                        {category.missing_course_options} credits
                      </p>
                     )}
                   </div>
                 ))}
               </div>
             )}
           </div>

            <div className="dashboard-card">
              <h2>Degree Requirements</h2>

              {requirementsError && (
                <p className="error-message">{requirementsError}</p>
              )}

              {!requirements && !requirementsError && (
                <p>Loading degree requirements...</p>
              )}

              {requirements && (
                <div className="requirements-section">
                  <h3>{requirements.name}</h3>

                  {requirements.credits_required && (
                    <p>
                      <strong>Total Credits Required:</strong>{" "}
                      {requirements.credits_required}
                    </p>
                  )}

                  {requirements.description && (
                    <p>{requirements.description}</p>
                  )}

                  {requirements.children &&
                    requirements.children.map((category) => (
                      <div key={category.id} className="requirement-category">
                        <h4>{category.name}</h4>

                        {category.credits_required && (
                          <p>Required Credits: {category.credits_required}</p>
                        )}

                        {category.children &&
                          category.children.map((course) => (
                            <div key={course.id} className="requirement-course">
                              <strong>{course.course?.code}</strong> -{" "}
                              {course.course?.name}
                              <span> ({course.course?.credits} credits)</span>
                            </div>
                          ))}
                      </div>
                    ))}
                </div>
              )}
            </div>
            <div className="dashboard-card">
              <h2>Study Plan</h2>

              <div className="form-group">
                <label>Planning Strategy</label>

                <select
                  value={planStrategy}
                  onChange={(event) => setPlanStrategy(event.target.value)}
                >
                  <option value="fastest">Fastest Graduation</option>

                  <option value="balanced">Balanced Workload</option>
                </select>
              </div>

              <div className="form-group">
                <label>Maximum Credits Per Semester</label>

                <input
                  type="number"
                  value={maxCreditsPerSemester}
                  onChange={(event) =>
                    setMaxCreditsPerSemester(event.target.value)
                  }
                  min="1"
                  max="30"
                />
              </div>

              <div className="form-group">
                <label>Start Term</label>

                <select
                  value={startTerm}
                  onChange={(event) => setStartTerm(event.target.value)}
                >
                  <option value="">Select start term</option>
                  <option value="Spring">Spring</option>
                  <option value="Summer">Summer</option>
                  <option value="Fall">Fall</option>
                </select>
              </div>

              <div className="form-group">
                <label>Start Year</label>

                <input
                  type="number"
                  value={startYear}
                  onChange={(event) => setStartYear(event.target.value)}
                  min="2020"
                  max="2100"
                />
              </div>

              <button
                type="button"
                className="primary-button"
                onClick={generateStudyPlan}
                disabled={isGeneratingPlan}
              >
                {isGeneratingPlan ? "Generating..." : "Generate Study Plan"}
              </button>

              {studyPlanMessage && (
                <p className="success-message">{studyPlanMessage}</p>
              )}

              {studyPlanError && (
                <p className="error-message">{studyPlanError}</p>
              )}

              {studyPlan.length > 0 && (
                <div className="study-plan-results">
                  <h3>Generated Study Plan</h3>

                  {studyPlan.map((semester) => (
                    <div
                      key={`${semester.semester}-${semester.term}-${semester.academic_year}`}
                      className="semester-card"
                    >
                      <h4>
                        Semester {semester.semester} — {semester.term}{" "}
                        {semester.academic_year}
                      </h4>

                      {semester.courses.map((course) => (
                        <p key={course.code}>
                          <strong>{course.code}</strong>
                          {" — "}
                          {course.credits} credits
                        </p>
                      ))}

                      <p>
                        <strong>Total Credits:</strong> {semester.total_credits}
                      </p>
                    </div>
                  ))}
                </div>
              )}

              <div className="saved-plans-section">
                <h3>Saved Study Plans</h3>

                {isLoadingSavedPlans && <p>Loading saved plans...</p>}

                {savedPlansMessage && (
                  <p className="success-message">{savedPlansMessage}</p>
                )}

                {savedPlansError && (
                  <p className="error-message">{savedPlansError}</p>
                )}

                {!isLoadingSavedPlans && savedPlans.length === 0 && !savedPlansError && (
                  <p>No saved study plans yet. Generate a plan to get started.</p>
                )}

                {savedPlans.map((plan) => (
                  <div className="semester-card" key={plan.plan_id}>
                    <h4>Study Plan #{plan.plan_id}</h4>
                    <p><strong>Strategy:</strong> {plan.strategy}</p>
                    <p><strong>Status:</strong> {plan.status}</p>

                    {plan.semesters?.map((semester, index) => (
                      <div key={`${plan.plan_id}-${index}`}>
                        <h4>{semester.term} {semester.academic_year}</h4>
                        {semester.courses?.map((course, courseIndex) => (
                          <p key={`${course.code}-${courseIndex}`}>
                            <strong>{course.code}</strong> — {course.credits} credits
                          </p>
                        ))}
                        <p><strong>Total Credits:</strong> {semester.total_credits}</p>
                      </div>
                    ))}

                    <button
                      type="button"
                      className="primary-button"
                      onClick={() => deleteSavedPlan(plan.plan_id)}
                    >
                      Delete Plan
                    </button>
                  </div>
                ))}
              </div>
            </div>
          </main>
        </div>
      );
    }
    /*
     * ============================
     * PROGRAM MANAGEMENT
     * ============================
     */
    if (userRole === "coordinator" && showProgramManagement) {
      const loadStudentProfile = async () => {
        setStudentDashboardError("");

        const token = localStorage.getItem("access_token");

        try {
          const response = await fetch(
            "http://localhost:8000/students/profile",
            {
              method: "GET",
              headers: {
                Authorization: `Bearer ${token}`,
              },
            },
          );

          const data = await response.json();

          if (!response.ok) {
            setStudentDashboardError(
              data.detail || "Failed to load student profile.",
            );
            return;
          }

          setStudentProfile(data);
        } catch (err) {
          setStudentDashboardError(
            "Cannot connect to the backend. Make sure FastAPI is running.",
          );
        }
      };

      return (
        <div className="dashboard">
          <nav className="navbar">
            <div className="brand">🎓 Student Course Planner</div>

            <div className="nav-right">
              <span className="user-role">University Coordinator</span>

              <button className="logout-button" onClick={handleLogout}>
                Logout
              </button>
            </div>
          </nav>

          <main className="dashboard-content">
            <div className="welcome-section">
              <h1>Programs & Courses</h1>

              <p>
                Create and manage academic programs for your approved
                university.
              </p>
            </div>

            <div className="dashboard-card university-form-card">
              <h2>Add New Program</h2>

              <form onSubmit={handleProgramSubmit}>
                <div className="form-group">
                  <label>University ID</label>

                  <input
                    type="number"
                    value={selectedUniversityId}
                    onChange={(event) => {
                      setSelectedUniversityId(event.target.value);

                      if (event.target.value) {
                        loadPrograms(event.target.value);
                      } else {
                        setPrograms([]);
                      }
                    }}
                    placeholder="Enter university ID"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Program Name</label>

                  <input
                    type="text"
                    value={programName}
                    onChange={(event) => setProgramName(event.target.value)}
                    placeholder="e.g. MS Computer Science"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Degree Type</label>

                  <input
                    type="text"
                    value={degreeType}
                    onChange={(event) => setDegreeType(event.target.value)}
                    placeholder="e.g. MS"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Total Credits</label>

                  <input
                    type="number"
                    min="1"
                    value={totalCredits}
                    onChange={(event) => setTotalCredits(event.target.value)}
                    placeholder="e.g. 30"
                    required
                  />
                </div>

                <div className="form-actions">
                  <button type="submit" className="submit-button">
                    Create Program
                  </button>

                  <button
                    type="button"
                    className="card-button"
                    onClick={() => {
                      setShowProgramManagement(false);
                      setProgramMessage("");
                      setProgramError("");
                      setPrograms([]);
                    }}
                  >
                    Back to Dashboard
                  </button>
                </div>
              </form>

              {programMessage && (
                <div className="success-message">{programMessage}</div>
              )}

              {programError && (
                <div className="error-message">{programError}</div>
              )}
            </div>

            <div className="dashboard-card" style={{ marginTop: "25px" }}>
              <h2>Existing Programs</h2>
              <p>Programs loaded: {programs.length}</p>
              {!selectedUniversityId ? (
                <p>Enter a university ID to view existing programs.</p>
              ) : programs.length === 0 ? (
                <p>No programs found for this university.</p>
              ) : (
                <div>
                  {programs.map((program) => (
                    <div
                      key={program.id}
                      style={{
                        border: "1px solid #ddd",
                        borderRadius: "10px",
                        padding: "20px",
                        marginTop: "15px",
                      }}
                    >
                      <h3>{program.name}</h3>

                      <p>
                        <strong>Degree Type:</strong> {program.degree_type}
                      </p>

                      <p>
                        <strong>Total Credits:</strong> {program.total_credits}
                      </p>

                      <p>
                        <strong>University ID:</strong> {program.university_id}
                      </p>
                    </div>
                  ))}
                </div>
              )}
            </div>
            <div className="dashboard-card" style={{ marginTop: "25px" }}>
              <h2>Course Management</h2>

              <p>
                Create courses for your university and assign them to an
                academic program.
              </p>

              <form onSubmit={handleCourseSubmit}>
                <div className="form-group">
                  <label>University ID</label>

                  <input
                    type="number"
                    value={selectedCourseUniversityId}
                    onChange={(event) => {
                      setSelectedCourseUniversityId(event.target.value);

                      if (event.target.value) {
                        loadCourses(event.target.value);
                      } else {
                        setCourses([]);
                      }
                    }}
                    placeholder="Enter university ID"
                    required
                  />
                </div>
                <div className="management-section">
                  <h2>Prerequisite Management</h2>

                  <div>
                    <div className="form-group">
                      <label>Course</label>

                      <select
                        value={selectedCourseId}
                        onChange={(event) => {
                          const courseId = event.target.value;

                          setSelectedCourseId(courseId);
                          setSelectedRequiredCourseId("");

                          loadPrerequisites(courseId);
                        }}
                      >
                        <option value="">Select course</option>

                        {courses.map((course) => (
                          <option key={course.id} value={course.id}>
                            {course.code} - {course.name}
                          </option>
                        ))}
                      </select>
                    </div>

                    <div className="form-group">
                      <label>Required Course</label>

                      <select
                        value={selectedRequiredCourseId}
                        onChange={(event) =>
                          setSelectedRequiredCourseId(event.target.value)
                        }
                      >
                        <option value="">Select required course</option>

                        {courses
                          .filter(
                            (course) =>
                              String(course.id) !== String(selectedCourseId),
                          )
                          .map((course) => (
                            <option key={course.id} value={course.id}>
                              {course.code} - {course.name}
                            </option>
                          ))}
                      </select>
                    </div>

                    <div className="form-group">
                      <label>Minimum Grade</label>

                      <input
                        type="text"
                        placeholder="Example: B"
                        value={minimumGrade}
                        onChange={(event) =>
                          setMinimumGrade(event.target.value)
                        }
                        maxLength={10}
                      />
                    </div>

                    <button
                      type="button"
                      onClick={(event) => handleAddPrerequisite(event)}
                    >
                      Add Prerequisite
                    </button>
                  </div>

                  {prerequisiteMessage && (
                    <p className="success-message">{prerequisiteMessage}</p>
                  )}

                  {prerequisiteError && (
                    <p className="error-message">{prerequisiteError}</p>
                  )}

                  {selectedCourseId && (
                    <div className="existing-prerequisites">
                      <h3>Existing Prerequisites</h3>

                      {prerequisites.length === 0 ? (
                        <p>No prerequisites have been added for this course.</p>
                      ) : (
                        <ul>
                          {prerequisites.map((prerequisite) => (
                            <li key={prerequisite.id}>
                              <strong>{prerequisite.course_code}</strong>{" "}
                              {prerequisite.course_name}
                              {" → "}
                              requires{" "}
                              <strong>
                                {prerequisite.required_course_code}
                              </strong>{" "}
                              {prerequisite.required_course_name}
                              {prerequisite.minimum_grade && (
                                <>
                                  {" "}
                                  — Minimum Grade:{" "}
                                  <strong>{prerequisite.minimum_grade}</strong>
                                </>
                              )}
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  )}
                </div>
                <div className="form-group">
                  <label>Course Code</label>

                  <input
                    type="text"
                    value={courseCode}
                    onChange={(event) => setCourseCode(event.target.value)}
                    placeholder="e.g. CS 502"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Course Name</label>

                  <input
                    type="text"
                    value={courseName}
                    onChange={(event) => setCourseName(event.target.value)}
                    placeholder="e.g. Machine Learning"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Credits</label>

                  <input
                    type="number"
                    min="1"
                    value={courseCredits}
                    onChange={(event) => setCourseCredits(event.target.value)}
                    placeholder="e.g. 3"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Description</label>

                  <textarea
                    value={courseDescription}
                    onChange={(event) =>
                      setCourseDescription(event.target.value)
                    }
                    placeholder="Enter course description"
                    rows="4"
                  />
                </div>

                <div className="form-actions">
                  <button type="submit" className="submit-button">
                    Create Course
                  </button>
                </div>
              </form>

              {courseMessage && (
                <div className="success-message">{courseMessage}</div>
              )}

              {courseError && (
                <div className="error-message">{courseError}</div>
              )}
            </div>

            <div className="dashboard-card" style={{ marginTop: "25px" }}>
              <h2>Existing Courses</h2>
              {!selectedCourseUniversityId ? (
                <p>Enter a university ID to view existing courses.</p>
              ) : courses.length === 0 ? (
                <p>No courses found for this university.</p>
              ) : (
                <div>
                  {courses.map((course) => (
                    <div
                      key={course.id}
                      style={{
                        border: "1px solid #ddd",
                        borderRadius: "10px",
                        padding: "20px",
                        marginTop: "15px",
                      }}
                    >
                      <h3>
                        {course.code} - {course.name}
                      </h3>

                      <p>
                        <strong>Credits:</strong> {course.credits}
                      </p>

                      {course.description && (
                        <p>
                          <strong>Description:</strong> {course.description}
                        </p>
                      )}

                      <div className="form-group">
                        <label>Program ID</label>

                        <input
                          type="number"
                          value={selectedProgramId[course.id] || ""}
                          onChange={(event) =>
                            setSelectedProgramId((prev) => ({
                              ...prev,
                              [course.id]: event.target.value,
                            }))
                          }
                          placeholder="Enter program ID"
                        />
                      </div>

                      <button
                        type="button"
                        className="card-button"
                        onClick={() => {
                          handleAddCourseToProgram(course.id);
                        }}
                      >
                        Add Course to Program
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>
            {/* Prerequisite Management */}
            {/* Course Offering Management */}

            <div className="management-section">
              <h2>Course Offering Management</h2>

              <p>Create and manage course offerings for your university.</p>

              <div className="form-group">
                <label>University ID</label>

                <input
                  type="number"
                  value={offeringUniversityId}
                  onChange={(event) => {
                    const value = event.target.value;

                    setOfferingUniversityId(value);
                    setOfferingError("");
                    setOfferingMessage("");

                    if (value) {
                      loadCourses(value);
                      loadCourseOfferings(value);
                    } else {
                      setCourses([]);

                      setCourseOfferings([]);
                    }
                  }}
                  placeholder="Enter university ID"
                />
              </div>

              <div className="form-group">
                <label>Course</label>

                <select
                  value={selectedOfferingCourseId}
                  onChange={(event) =>
                    setSelectedOfferingCourseId(event.target.value)
                  }
                >
                  <option value="">Select course</option>

                  {courses
                    .filter(
                      (course) =>
                        !offeringUniversityId ||
                        String(course.university_id) ===
                          String(offeringUniversityId),
                    )
                    .map((course) => (
                      <option key={course.id} value={course.id}>
                        {course.code} - {course.name}
                      </option>
                    ))}
                </select>
              </div>

              <div className="form-group">
                <label>Term</label>

                <select
                  value={offeringTerm}
                  onChange={(event) => setOfferingTerm(event.target.value)}
                >
                  <option value="Spring">Spring</option>

                  <option value="Summer">Summer</option>

                  <option value="Fall">Fall</option>
                </select>
              </div>

              <div className="form-group">
                <label>Academic Year</label>

                <input
                  type="number"
                  value={offeringAcademicYear}
                  onChange={(event) =>
                    setOfferingAcademicYear(event.target.value)
                  }
                  placeholder="2026"
                />
              </div>

              <div className="form-group">
                <label>Availability</label>

                <select
                  value={offeringAvailable ? "true" : "false"}
                  onChange={(event) =>
                    setOfferingAvailable(event.target.value === "true")
                  }
                >
                  <option value="true">Available</option>

                  <option value="false">Not Available</option>
                </select>
              </div>

              <button
                type="button"
                className="card-button"
                onClick={handleCreateCourseOffering}
              >
                Create Course Offering
              </button>

              {offeringMessage && (
                <div className="success-message">{offeringMessage}</div>
              )}

              {offeringError && (
                <div className="error-message">{offeringError}</div>
              )}

              <h3>Existing Course Offerings</h3>

              {courseOfferings.length === 0 ? (
                <p>No course offerings found.</p>
              ) : (
                <div className="course-list">
                  {courseOfferings.map((offering) => (
                    <div key={offering.id} className="course-card">
                      <h3>
                        {offering.course_code} - {offering.course_name}
                      </h3>

                      <p>
                        <strong>Term:</strong> {offering.term}
                      </p>

                      <p>
                        <strong>Academic Year:</strong> {offering.academic_year}
                      </p>

                      <p>
                        <strong>Status:</strong>{" "}
                        {offering.is_available ? "Available" : "Not Available"}
                      </p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </main>
        </div>
      );
    }
    /*
     * ============================
     * NORMAL DASHBOARD
     * ============================
     */
    return (
      <div className="dashboard">
        <nav className="navbar">
          <div className="brand">🎓 Student Course Planner</div>

          <div className="nav-right">
            <span className="user-role">
              {userRole === "coordinator"
                ? "University Coordinator"
                : "Student"}
            </span>

            <button className="logout-button" onClick={handleLogout}>
              Logout
            </button>
          </div>
        </nav>

        <main className="dashboard-content">
          <div className="welcome-section">
            <h1>Welcome, {userName}!</h1>

            <p>
              {userRole === "coordinator"
                ? "Manage your university, academic programs, and policies."
                : "Plan your courses, track your progress, and stay on track for graduation."}
            </p>
          </div>
          {coordinatorUniversityError && (
            <div className="error-message">{coordinatorUniversityError}</div>
          )}

          <div className="dashboard-card">
            <div className="card-icon">🏫</div>

            <h2>My Universities</h2>

            {coordinatorUniversities.length === 0 ? (
              <p>No approved universities are currently assigned to you.</p>
            ) : (
              coordinatorUniversities.map((university) => (
                <div
                  key={university.id}
                  style={{
                    border: "1px solid #ddd",
                    borderRadius: "10px",
                    padding: "15px",
                    marginTop: "15px",
                  }}
                >
                  <h3>{university.name}</h3>

                  <p>
                    <strong>Location:</strong> {university.location}
                  </p>

                  <p>
                    <strong>Status:</strong> {university.approval_status}
                  </p>

                  {university.website && (
                    <p>
                      <strong>Website:</strong> {university.website}
                    </p>
                  )}
                </div>
              ))
            )}
          </div>
          {userRole === "coordinator" ? (
            <>
              <div className="dashboard-grid">
                <div className="dashboard-card">
                  <div className="card-icon">🏫</div>

                  <h2>Add University</h2>

                  <p>
                    Register a university and submit it for platform approval.
                  </p>

                  <button
                    className="card-button"
                    onClick={() => setShowUniversityForm(true)}
                  >
                    Register University
                  </button>
                </div>

                <div className="dashboard-card">
                  <div className="card-icon">📄</div>

                  <h2>University Policies</h2>

                  <p>
                    Upload degree requirements, policies, and academic
                    documents.
                  </p>

                  <button
                    className="card-button"
                    onClick={() => {
                      setShowDocumentUpload(true);
                      setDocumentUploadMessage("");
                      setDocumentUploadError("");
                    }}
                  >
                    Upload Documents
                  </button>
                </div>

                <div className="dashboard-card">
                  <div className="card-icon">📚</div>

                  <h2>Programs & Courses</h2>

                  <p>Manage programs, courses, prerequisites, and offerings.</p>

                  <button
                    className="card-button"
                    onClick={() => {
                      setShowProgramManagement(true);
                      setProgramMessage("");
                      setProgramError("");
                    }}
                  >
                    Manage Academic Data
                  </button>
                </div>
              </div>
              {/* Upload Academic Document */}
              {showDocumentUpload && (
                <div className="management-section">
                  <h2>Upload Academic Document</h2>

                  <p>
                    Upload degree requirements, policies, course catalogs, or
                    other academic documents.
                  </p>

                  {documentUploadMessage && (
                    <div className="success-message">
                      {documentUploadMessage}
                    </div>
                  )}

                  {documentUploadError && (
                    <div className="error-message">{documentUploadError}</div>
                  )}

                  <div className="form-group">
                    <label>University</label>

                    <select
                      value={documentUniversityId}
                      onChange={(event) => {
                        const universityId = event.target.value;

                        setDocumentUniversityId(universityId);
                        setDocumentProgramId("");

                        if (universityId) {
                          loadUniversityPrograms(universityId);
                        } else {
                          setUniversityPrograms([]);
                        }
                      }}
                    >
                      <option value="">Select University</option>

                      {coordinatorUniversities.map((university) => (
                        <option key={university.id} value={university.id}>
                          {university.name}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="form-group">
                    <label>Document Type</label>

                    <select
                      value={documentType}
                      onChange={(event) => setDocumentType(event.target.value)}
                    >
                      <option value="degree_requirements">
                        Degree Requirements
                      </option>

                      <option value="course_catalog">Course Catalog</option>

                      <option value="prerequisites">Prerequisites</option>

                      <option value="university_policy">
                        University Policy
                      </option>

                      <option value="course_offerings">Course Offerings</option>

                      <option value="handbook">Academic Handbook</option>
                    </select>
                  </div>

                  <div className="form-group">
                    <label>Program</label>

                    <select
                      value={documentProgramId}
                      onChange={(event) =>
                        setDocumentProgramId(event.target.value)
                      }
                      disabled={!documentUniversityId}
                    >
                      <option value="">Select Program</option>

                      {universityPrograms.map((program) => (
                        <option key={program.id} value={program.id}>
                          {program.name} ({program.degree_type})
                        </option>
                      ))}
                    </select>

                    {programListError && (
                      <div className="error-message">{programListError}</div>
                    )}
                  </div>
                  <div className="form-group">
                    <label>Academic File</label>

                    <input
                      type="file"
                      accept=".pdf,.csv,.xlsx,.xls"
                      onChange={(event) =>
                        setDocumentFile(event.target.files[0] || null)
                      }
                    />
                  </div>

                  <button
                    className="card-button"
                    onClick={uploadAcademicDocument}
                    disabled={documentUploading}
                  >
                    {documentUploading ? "Uploading..." : "Upload Document"}
                  </button>

                  <button
                    className="card-button"
                    onClick={() => {
                      setShowDocumentUpload(false);
                      setDocumentUploadMessage("");
                      setDocumentUploadError("");
                    }}
                  >
                    Cancel
                  </button>
                </div>
              )}
              {/* Academic Documents */}
              <div className="management-section">
                <h2>Academic Documents</h2>

                <p>
                  View uploaded academic documents and approve processed
                  documents.
                </p>

                {coordinatorUniversities.length === 0 ? (
                  <p>No approved universities are currently assigned to you.</p>
                ) : (
                  coordinatorUniversities.map((university) => (
                    <div key={university.id} style={{ marginTop: "20px" }}>
                      <h3>{university.name}</h3>

                      <button
                        className="card-button"
                        onClick={() => loadUniversityDocuments(university.id)}
                      >
                        Load Documents
                      </button>

                      {documentListError && (
                        <div className="error-message">{documentListError}</div>
                      )}

                      {universityDocuments
                        .filter(
                          (document) =>
                            document.university_id === university.id,
                        )
                        .map((document) => (
                          <div
                            key={document.id}
                            style={{
                              border: "1px solid #ddd",
                              borderRadius: "10px",
                              padding: "15px",
                              marginTop: "15px",
                            }}
                          >
                            <h3>{document.filename}</h3>

                            <p>
                              <strong>Document Type:</strong>{" "}
                              {document.document_type}
                            </p>

                            <p>
                              <strong>Processing:</strong>{" "}
                              {document.processing_status}
                            </p>

                            <p>
                              <strong>Approval:</strong>{" "}
                              {document.approval_status}
                            </p>

                            {document.program_id && (
                              <p>
                                <strong>Program ID:</strong>{" "}
                                {document.program_id}
                              </p>
                            )}

                            {document.approval_status === "pending" &&
                              document.processing_status === "processed" && (
                                <button
                                  className="card-button"
                                  onClick={() => approveDocument(document.id)}
                                  disabled={approvingDocumentId === document.id}
                                >
                                  {approvingDocumentId === document.id
                                    ? "Approving..."
                                    : "Approve Document"}
                                </button>
                              )}

                            {document.approval_status === "approved" && (
                              <p className="success-message">
                                Document approved
                              </p>
                            )}
                          </div>
                        ))}
                    </div>
                  ))
                )}
              </div>
              {/* Policy Management */}
              <div className="management-section">
                <h2>Policy Management</h2>

                <p>
                  Manage university policies used by the Student Course Planner.
                </p>

                {coordinatorUniversities.length === 0 ? (
                  <p>No approved universities are currently assigned to you.</p>
                ) : (
                  <>
                    <div className="form-group">
                      <label>University</label>

                      <select
                        value={policyUniversityId}
                        onChange={(event) => {
                          const value = event.target.value;

                          setPolicyUniversityId(value);
                          setPolicyProgramId("");
                          setUniversityPolicies([]);
                          setPolicyMessage("");
                          setPolicyError("");

                          if (value) {
                            loadUniversityPolicies(value);
                          }
                        }}
                      >
                        <option value="">Select University</option>

                        {coordinatorUniversities.map((university) => (
                          <option key={university.id} value={university.id}>
                            {university.name}
                          </option>
                        ))}
                      </select>
                    </div>

                    {policyUniversityId && (
                      <>
                        <div className="form-group">
                          <label>Program ID (optional)</label>

                          <input
                            type="number"
                            value={policyProgramId}
                            onChange={(event) =>
                              setPolicyProgramId(event.target.value)
                            }
                            placeholder="Enter program ID"
                          />
                        </div>

                        <div className="form-group">
                          <label>Policy Name</label>

                          <input
                            type="text"
                            value={policyName}
                            onChange={(event) =>
                              setPolicyName(event.target.value)
                            }
                            placeholder="Example: max_credits_per_semester"
                          />
                        </div>

                        <div className="form-group">
                          <label>Policy Value</label>

                          <input
                            type="text"
                            value={policyValue}
                            onChange={(event) =>
                              setPolicyValue(event.target.value)
                            }
                            placeholder="Example: 9"
                          />
                        </div>

                        <div className="form-group">
                          <label>Description</label>

                          <input
                            type="text"
                            value={policyDescription}
                            onChange={(event) =>
                              setPolicyDescription(event.target.value)
                            }
                            placeholder="Describe this policy"
                          />
                        </div>

                        <button
                          className="card-button"
                          onClick={handleCreatePolicy}
                        >
                          Add Policy
                        </button>

                        {policyMessage && (
                          <p className="success-message">{policyMessage}</p>
                        )}

                        {policyError && (
                          <div className="error-message">{policyError}</div>
                        )}

                        <div style={{ marginTop: "25px" }}>
                          <h3>Existing Policies</h3>

                          {universityPolicies.length === 0 ? (
                            <p>No policies found for this university.</p>
                          ) : (
                            universityPolicies.map((policy) => (
                              <div
                                key={policy.id}
                                style={{
                                  border: "1px solid #ddd",
                                  borderRadius: "10px",
                                  padding: "15px",
                                  marginTop: "15px",
                                }}
                              >
                                <p>
                                  <strong>Policy:</strong> {policy.policy_name}
                                </p>

                                <p>
                                  <strong>Value:</strong> {policy.policy_value}
                                </p>

                                {policy.description && (
                                  <p>
                                    <strong>Description:</strong>{" "}
                                    {policy.description}
                                  </p>
                                )}

                                {policy.program_id && (
                                  <p>
                                    <strong>Program ID:</strong>{" "}
                                    {policy.program_id}
                                  </p>
                                )}

                                <p>
                                  <strong>Policy ID:</strong> {policy.id}
                                </p>
                              </div>
                            ))
                          )}
                        </div>
                      </>
                    )}
                  </>
                )}
              </div>
            </>
          ) : (
            <div className="dashboard-grid">
              <div className="dashboard-card">
                <div className="card-icon">🏫</div>

                <h2>University & Program</h2>

                <p>Select your university and academic program.</p>

                <button className="card-button">Select Program</button>
              </div>

              <div className="dashboard-card">
                <div className="card-icon">📚</div>

                <h2>Completed Courses</h2>

                <p>Add the courses you have already completed.</p>

                <button className="card-button">Add Courses</button>
              </div>

              <div className="dashboard-card">
                <div className="card-icon">📋</div>

                <h2>Study Plan</h2>

                <p>Generate a semester-by-semester course plan.</p>

                <button
                  className="card-button"
                  onClick={() => setShowStudyPlan(true)}
                >
                  Create Plan
                </button>
              </div>

              <div className="dashboard-card">
                <div className="card-icon">📊</div>

                <h2>Progress</h2>

                <p>Track your completed credits and graduation progress.</p>

                <button className="card-button">View Progress</button>
              </div>
            </div>
          )}
          {userRole === "student" && showStudyPlan && (
            <div className="study-plan-section">
              <div className="study-plan-header">
                <h2>📋 Create Study Plan</h2>

                <button
                  className="card-button"
                  onClick={() => setShowStudyPlan(false)}
                >
                  Back to Dashboard
                </button>
              </div>

              <p>
                Generate a semester-by-semester plan based on your completed
                courses and program requirements.
              </p>

              <div className="study-plan-form">
                <div className="form-group">
                  <label>Planning Strategy</label>

                  <select
                    value={planStrategy}
                    onChange={(event) => setPlanStrategy(event.target.value)}
                  >
                    <option value="fastest">Fastest Graduation</option>

                    <option value="balanced">Balanced Workload</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Maximum Credits Per Semester</label>

                  <input
                    type="number"
                    min="1"
                    value={maxCreditsPerSemester}
                    onChange={(event) =>
                      setMaxCreditsPerSemester(event.target.value)
                    }
                  />
                </div>

                <div className="form-group">
                  <label>Starting Term</label>

                  <select
                    value={startTerm}
                    onChange={(event) => setStartTerm(event.target.value)}
                  >
                    <option value="Spring">Spring</option>
                    <option value="Summer">Summer</option>
                    <option value="Fall">Fall</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>Starting Year</label>

                  <input
                    type="number"
                    min="2000"
                    max="2100"
                    value={startYear}
                    onChange={(event) => setStartYear(event.target.value)}
                  />
                </div>

                <button
                  className="card-button"
                  onClick={generateStudyPlan}
                  disabled={isGeneratingPlan}
                >
                  {isGeneratingPlan ? "Generating..." : "Generate Study Plan"}
                </button>
              </div>

              {studyPlanMessage && (
                <div className="success-message">{studyPlanMessage}</div>
              )}

              {studyPlanError && (
                <div className="error-message">{studyPlanError}</div>
              )}

              {studyPlan.length > 0 && (
                <div className="generated-plan">
                  <h2>Generated Study Plan</h2>

                  {studyPlan.map((semester) => (
                    <div className="dashboard-card" key={semester.semester}>
                      <h3>Semester {semester.semester}</h3>

                      <p>
                        {semester.term} {semester.academic_year}
                      </p>

                      {semester.courses.map((course) => (
                        <div key={course.code} className="planned-course">
                          <strong>{course.code}</strong>

                          <span>{course.credits} credits</span>
                        </div>
                      ))}

                      <p>
                        <strong>Total Credits: {semester.total_credits}</strong>
                      </p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </main>
      </div>
    );
  }

  /*
   * ============================
   * LOGIN / REGISTER
   * ============================
   */
  return (
    <div className="app">
      <div className="auth-container">
        <div className="auth-card">
          <div className="logo">🎓</div>

          <h1>Student Course Planner</h1>

          <p className="subtitle">
            Plan your courses. Track your progress. Graduate on time.
          </p>

          <div className="tabs">
            <button
              type="button"
              className={isLogin ? "tab active" : "tab"}
              onClick={() => {
                setIsLogin(true);
                setMessage("");
                setError("");
              }}
            >
              Login
            </button>

            <button
              type="button"
              className={!isLogin ? "tab active" : "tab"}
              onClick={() => {
                setIsLogin(false);
                setMessage("");
                setError("");
              }}
            >
              Register
            </button>
          </div>

          <form onSubmit={handleSubmit}>
            {!isLogin && (
              <>
                <div className="form-group">
                  <label>Full Name</label>

                  <input
                    type="text"
                    value={fullName}
                    onChange={(event) => setFullName(event.target.value)}
                    placeholder="Enter your full name"
                    required
                  />
                </div>

                <div className="form-group">
                  <label>Register As</label>

                  <select
                    value={role}
                    onChange={(event) => setRole(event.target.value)}
                  >
                    <option value="student">Student</option>

                    <option value="coordinator">University Coordinator</option>
                  </select>
                </div>
              </>
            )}

            <div className="form-group">
              <label>Email</label>

              <input
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="Enter your email"
                required
              />
            </div>

            <div className="form-group">
              <label>Password</label>

              <input
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                placeholder="Enter your password"
                required
              />
            </div>

            <button type="submit" className="submit-button">
              {isLogin ? "Login" : "Create Account"}
            </button>
          </form>

          {message && <div className="success-message">{message}</div>}

          {error && <div className="error-message">{error}</div>}

          <p className="switch-text">
            {isLogin ? "Don't have an account?" : "Already have an account?"}

            <button
              type="button"
              className="switch-button"
              onClick={() => {
                setIsLogin(!isLogin);
                setMessage("");
                setError("");
              }}
            >
              {isLogin ? "Register" : "Login"}
            </button>
          </p>
        </div>
      </div>
    </div>
  );
}

export default App;
