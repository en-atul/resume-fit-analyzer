'use client';

import { useState, useRef, useEffect } from 'react';
import { 
  FileText, 
  Briefcase, 
  Search, 
  Target, 
  Bot, 
  Upload, 
  Clock, 
  CheckCircle, 
  XCircle, 
  AlertCircle,
  Play,
  Loader2,
  Users,
  TrendingUp,
  Zap
} from 'lucide-react';

interface AgentTask {
  id: string;
  agent_name: string;
  task_type: string;
  description: string;
  priority: string;
  status: 'pending' | 'in_progress' | 'completed' | 'failed';
  created_at: string;
  started_at?: string;
  completed_at?: string;
  result?: any;
  error?: string;
}

interface WorkflowStatus {
  workflow_id: string;
  name: string;
  status: string;
  progress: number;
  total_tasks: number;
  completed_tasks: number;
  tasks: AgentTask[];
}

export default function Home() {
  const [workflowStatus, setWorkflowStatus] = useState<WorkflowStatus | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [jobDescription, setJobDescription] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const startMatching = async () => {
    if (!resumeFile || !jobDescription) {
      alert('Please select a resume file and enter job description');
      return;
    }

    setIsProcessing(true);
    const formData = new FormData();
    formData.append('resume', resumeFile);
    formData.append('job_text', jobDescription);

    try {
      const response = await fetch('http://localhost:8000/match-with-agents', {
        method: 'POST',
        body: formData,
      });

      const result = await response.json();
      if (result.workflow_id) {
        pollWorkflowStatus(result.workflow_id);
      }
    } catch (error) {
      console.error('Error starting analysis:', error);
      alert('Error starting analysis');
      setIsProcessing(false);
    }
  };

  const pollWorkflowStatus = async (workflowId: string) => {
    try {
      const response = await fetch(`http://localhost:8000/workflow-status/${workflowId}`);
      const status = await response.json();
      setWorkflowStatus(status);

      if (status.status !== 'completed' && status.status !== 'failed') {
        setTimeout(() => pollWorkflowStatus(workflowId), 2000);
      } else {
        setIsProcessing(false);
      }
    } catch (error) {
      console.error('Error polling status:', error);
      setIsProcessing(false);
    }
  };

  const handleFileDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const files = e.dataTransfer.files;
    if (files.length > 0 && files[0].type === 'application/pdf') {
      setResumeFile(files[0]);
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setResumeFile(e.target.files[0]);
    }
  };

  const getAgentIcon = (agentName: string) => {
    if (agentName.includes('Resume')) return <FileText className="w-6 h-6 text-blue-600" />;
    if (agentName.includes('Job')) return <Briefcase className="w-6 h-6 text-purple-600" />;
    if (agentName.includes('Search')) return <Search className="w-6 h-6 text-green-600" />;
    if (agentName.includes('Match')) return <Target className="w-6 h-6 text-orange-600" />;
    return <Bot className="w-6 h-6 text-gray-600" />;
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'pending': return <Clock className="w-4 h-4 text-gray-500" />;
      case 'in_progress': return <Loader2 className="w-4 h-4 text-yellow-500 animate-spin" />;
      case 'completed': return <CheckCircle className="w-4 h-4 text-green-500" />;
      case 'failed': return <XCircle className="w-4 h-4 text-red-500" />;
      default: return <AlertCircle className="w-4 h-4 text-gray-500" />;
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority.toLowerCase()) {
      case 'critical': return 'text-red-600 font-bold';
      case 'high': return 'text-orange-600 font-semibold';
      case 'medium': return 'text-yellow-600';
      case 'low': return 'text-gray-600';
      default: return 'text-gray-600';
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="flex">
        <div className="w-80 bg-white border-r border-gray-200 p-6 overflow-y-auto">
          <div className="flex items-center gap-2 mb-6">
            <Bot className="w-6 h-6 text-blue-600" />
            <h2 className="text-xl font-bold text-gray-800">Agent Workflow</h2>
          </div>
          
          {!workflowStatus ? (
            <div className="text-center text-gray-500 py-8">
              <div className="flex justify-center mb-4">
                <Clock className="w-12 h-12 text-gray-400" />
              </div>
              <p className="font-medium">No active workflow</p>
              <p className="text-sm">Upload a resume to see agents in action</p>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="bg-gray-50 p-4 rounded-lg">
                <div className="flex justify-between items-center mb-2">
                  <h3 className="font-semibold text-gray-800">Overall Progress</h3>
                  <span className="text-sm text-gray-600">{workflowStatus.progress.toFixed(1)}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-blue-500 h-2 rounded-full transition-all duration-300"
                    style={{ width: `${workflowStatus.progress}%` }}
                  ></div>
                </div>
                <p className="text-xs text-gray-500 mt-1">
                  {workflowStatus.completed_tasks}/{workflowStatus.total_tasks} tasks completed
                </p>
              </div>

              <div className="space-y-3">
                {workflowStatus.tasks.map((task) => (
                  <div 
                    key={task.id}
                    className={`p-4 rounded-lg border-2 transition-all duration-300 ${
                      task.status === 'in_progress' 
                        ? 'border-blue-300 bg-blue-50' 
                        : task.status === 'completed'
                        ? 'border-green-300 bg-green-50'
                        : task.status === 'failed'
                        ? 'border-red-300 bg-red-50'
                        : 'border-gray-200 bg-white'
                    }`}
                  >
                    <div className="flex items-start space-x-3">
                      <div className="flex-shrink-0">{getAgentIcon(task.agent_name)}</div>
                      <div className="flex-1">
                        <div className="flex items-center justify-between mb-1">
                          <h4 className="font-semibold text-sm text-gray-800">{task.agent_name}</h4>
                          <div className="flex items-center space-x-2">
                            {getStatusIcon(task.status)}
                            <span className={`text-xs ${getPriorityColor(task.priority)}`}>
                              {task.priority}
                            </span>
                          </div>
                        </div>
                        <p className="text-xs text-gray-600 mb-2">{task.description}</p>
                        
                        <div className="w-full bg-gray-200 rounded-full h-1 mb-2">
                          <div 
                            className={`h-1 rounded-full transition-all duration-500 ${
                              task.status === 'completed' ? 'bg-green-400' :
                              task.status === 'in_progress' ? 'bg-blue-400' :
                              task.status === 'failed' ? 'bg-red-400' : 'bg-gray-300'
                            }`}
                            style={{ 
                              width: task.status === 'completed' ? '100%' : 
                                     task.status === 'in_progress' ? '60%' : '0%' 
                            }}
                          ></div>
                        </div>
                        
                        <div className="flex justify-between text-xs text-gray-500">
                          <span className="capitalize">{task.status.replace('_', ' ')}</span>
                          {task.started_at && (
                            <span>
                              {new Date(task.started_at).toLocaleTimeString()}
                            </span>
                          )}
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="flex-1 p-8">
          <div className="max-w-4xl mx-auto">
            <div className="text-center mb-8">
              <div className="flex items-center justify-center gap-3 mb-4">
                <Bot className="w-8 h-8 text-blue-600" />
                <h1 className="text-3xl font-bold text-gray-900">
                  Resume Match Multi-Agent System
                </h1>
              </div>
              <p className="text-gray-600">
                Upload a resume and job description to see how our AI agents prioritize and execute tasks
              </p>
            </div>

            <div className="bg-white rounded-lg shadow-lg p-8">
              <div className="flex items-center gap-2 mb-6">
                <FileText className="w-6 h-6 text-blue-600" />
                <h2 className="text-xl font-semibold">Upload Resume & Job Description</h2>
              </div>
              
              <div 
                className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-blue-400 transition-colors cursor-pointer"
                onDrop={handleFileDrop}
                onDragOver={(e) => e.preventDefault()}
                onClick={() => fileInputRef.current?.click()}
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf"
                  onChange={handleFileSelect}
                  className="hidden"
                />
                {resumeFile ? (
                  <div>
                    <div className="flex justify-center mb-2">
                      <FileText className="w-12 h-12 text-green-600" />
                    </div>
                    <p className="text-green-600 font-medium">{resumeFile.name}</p>
                    <p className="text-sm text-gray-500">Click to change file</p>
                  </div>
                ) : (
                  <div>
                    <div className="flex justify-center mb-2">
                      <Upload className="w-12 h-12 text-gray-400" />
                    </div>
                    <p className="text-gray-600">Drag & drop your resume PDF here</p>
                    <p className="text-sm text-gray-500">or click to browse</p>
                  </div>
                )}
              </div>

              <div className="mt-6">
                <label className="flex items-center gap-2 text-sm font-medium text-gray-700 mb-2">
                  <Briefcase className="w-4 h-4" />
                  Job Description
                </label>
                <textarea
                  value={jobDescription}
                  onChange={(e) => setJobDescription(e.target.value)}
                  placeholder="Paste the job description here..."
                  className="w-full h-32 p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                />
              </div>

              <div className="mt-6 text-center">
                <button
                  onClick={startMatching}
                  disabled={isProcessing || !resumeFile || !jobDescription}
                  className="bg-blue-600 text-white px-8 py-3 rounded-lg font-medium hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors flex items-center gap-2 mx-auto"
                >
                  {isProcessing ? (
                    <>
                      <Loader2 className="w-5 h-5 animate-spin" />
                      Processing...
                    </>
                  ) : (
                    <>
                      <Play className="w-5 h-5" />
                      Start Multi-Agent Analysis
                    </>
                  )}
                </button>
              </div>

              {workflowStatus && workflowStatus.status === 'completed' && (
                <div className="mt-8 p-6 bg-green-50 border border-green-200 rounded-lg">
                  <div className="flex items-center gap-2 mb-4">
                    <CheckCircle className="w-6 h-6 text-green-600" />
                    <h3 className="text-lg font-semibold text-green-800">Analysis Complete!</h3>
                  </div>
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div className="flex items-center gap-2">
                      <Users className="w-4 h-4 text-gray-500" />
                      <span className="font-medium">Total Tasks:</span> {workflowStatus.total_tasks}
                    </div>
                    <div className="flex items-center gap-2">
                      <CheckCircle className="w-4 h-4 text-green-500" />
                      <span className="font-medium">Completed:</span> {workflowStatus.completed_tasks}
                    </div>
                    <div className="flex items-center gap-2">
                      <TrendingUp className="w-4 h-4 text-green-500" />
                      <span className="font-medium">Success Rate:</span> 100%
                    </div>
                    <div className="flex items-center gap-2">
                      <Zap className="w-4 h-4 text-yellow-500" />
                      <span className="font-medium">Processing Time:</span> ~{workflowStatus.total_tasks * 1.2}s
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
