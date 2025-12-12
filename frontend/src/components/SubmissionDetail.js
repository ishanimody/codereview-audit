import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { api } from "../api";
import {
  Box,
  Typography,
  Paper,
  Chip,
  Divider,
  CircularProgress,
  Button,
  Alert,
  Card,
  CardContent
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import ErrorIcon from "@mui/icons-material/Error";
import WarningIcon from "@mui/icons-material/Warning";

export default function SubmissionDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [submission, setSubmission] = useState(null);

  useEffect(() => {
    fetchSubmissionDetails();
  }, [id]);

  const fetchSubmissionDetails = async () => {
    try {
      setLoading(true);
      const response = await api.get(`/submissions/${id}/details`);
      setSubmission(response.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to load submission details");
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 90) return "success";
    if (score >= 75) return "info";
    if (score >= 60) return "warning";
    return "error";
  };

  const getScoreIcon = (score) => {
    if (score >= 75) return <CheckCircleIcon />;
    if (score >= 50) return <WarningIcon />;
    return <ErrorIcon />;
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="60vh">
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Box p={4}>
        <Alert severity="error">{error}</Alert>
        <Button
          startIcon={<ArrowBackIcon />}
          onClick={() => navigate("/")}
          sx={{ mt: 2 }}
        >
          Back to Dashboard
        </Button>
      </Box>
    );
  }

  if (!submission) {
    return <Box p={4}><Typography>No submission found</Typography></Box>;
  }

  const result = submission.review_result;
  const issuesList = result.issues.split('\n').filter(i => i.trim() !== '' && i !== 'No issues found');

  return (
    <Box p={4}>
      <Button
        startIcon={<ArrowBackIcon />}
        onClick={() => navigate("/")}
        sx={{ mb: 2 }}
      >
        Back to Dashboard
      </Button>

      <Typography variant="h4" gutterBottom>
        Submission Details
      </Typography>

      {/* File Info */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="body1" gutterBottom>
          <strong>File:</strong> {submission.filename}
        </Typography>
        <Box display="flex" alignItems="center" gap={2} mt={2}>
          <Typography variant="body1">
            <strong>Score:</strong>
          </Typography>
          <Chip
            icon={getScoreIcon(result.score)}
            label={result.score}
            color={getScoreColor(result.score)}
            size="medium"
          />
        </Box>
      </Paper>

      {/* Summary */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom>
          Summary
        </Typography>
        <Typography variant="body2" color="text.secondary">
          {result.summary}
        </Typography>
      </Paper>

      {/* Issues */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom>
          Issues
        </Typography>
        {issuesList.length === 0 ? (
          <Box display="flex" alignItems="center" gap={1}>
            <Typography>No issues found</Typography>
            <span role="img" aria-label="party">🎉</span>
          </Box>
        ) : (
          <Box>
            {issuesList.map((issue, index) => (
              <Alert
                severity={
                  issue.includes("[SECURITY]") ? "error" :
                  issue.includes("[PERFORMANCE]") ? "warning" :
                  "info"
                }
                sx={{ mb: 1 }}
                key={index}
              >
                {issue}
              </Alert>
            ))}
          </Box>
        )}
      </Paper>

      {/* LLM Analysis */}
      <Paper sx={{ p: 3, mb: 3, bgcolor: "primary.main", color: "primary.contrastText" }}>
        <Typography variant="h6" gutterBottom>
          LLM Analysis
        </Typography>
        <Divider sx={{ my: 2, bgcolor: "rgba(255,255,255,0.2)" }} />
        <Typography
          variant="body1"
          sx={{
            whiteSpace: "pre-wrap",
            lineHeight: 1.8,
            fontFamily: "inherit"
          }}
        >
          {submission.llm_analysis}
        </Typography>
      </Paper>

      {/* Suggestions */}
      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h6" gutterBottom>
          Suggestions
        </Typography>
        <Box sx={{ mt: 2 }}>
          {submission.suggestions.map((suggestion, index) => (
            <Card key={index} sx={{ mb: 2, bgcolor: "background.default" }}>
              <CardContent>
                <Typography variant="body1">
                  {index + 1}. {suggestion}
                </Typography>
              </CardContent>
            </Card>
          ))}
        </Box>
      </Paper>
    </Box>
  );
}