import { AgentType } from './constants'
import type { Patient, Report, ReasoningBubble, LogEntry, Metrics, TimelineNode } from './types'

// Patients
export const mockPatients: Patient[] = [
  {
    id: 'p1',
    name: 'John D.',
    age: 67,
    scanType: 'Chest X-Ray',
    riskScore: 'HIGH',
    timestamp: '2024-01-15T08:30:00Z',
    confidence: 0.89,
  },
  {
    id: 'p2',
    name: 'Maria L.',
    age: 45,
    scanType: 'Pathology Study',
    riskScore: 'MEDIUM',
    timestamp: '2024-01-15T14:20:00Z',
    confidence: 0.76,
  },
  {
    id: 'p3',
    name: 'Robert T.',
    age: 52,
    scanType: 'Longitudinal Study',
    riskScore: 'LOW',
    timestamp: '2024-01-15T10:15:00Z',
    confidence: 0.87,
  },
]

// Reports
export const mockReports: Record<AgentType, Report[]> = {
  OncoRAX: [
    {
      id: 'r1',
      agent: 'OncoRAX',
      findings: 'Bilateral lower lobe opacities are present, consistent with airspace consolidation. The opacities are patchy and asymmetric, more pronounced in the right lower lobe. No pleural effusion is identified. The cardiac silhouette is within normal limits. The mediastinal contours are unremarkable.',
      impression: 'Acute bacterial pneumonia, most likely community-acquired. The distribution and appearance are consistent with a lower respiratory tract infection. Clinical correlation and follow-up imaging in 7-10 days are recommended.',
      differential: [
        'Bacterial pneumonia (most likely)',
        'Atelectasis',
        'Pleural effusion (ruled out)',
        'Pulmonary edema (less likely given clinical context)',
      ],
      recommendations: 'Initiate empiric antibiotic therapy targeting common respiratory pathogens. Consider sputum culture and blood cultures if patient is febrile. Follow-up chest X-ray in 7-10 days to assess response to treatment. Monitor oxygen saturation and respiratory status closely.',
      confidence: {
        findings: 0.92,
        impression: 0.89,
        differential: 0.85,
        recommendations: 0.88,
      },
      doctorSummary: 'Chest X-ray demonstrates bilateral lower lobe opacities consistent with airspace consolidation, most pronounced in the right lower lobe. Findings are consistent with acute bacterial pneumonia. No pleural effusion or cardiomegaly. Recommend empiric antibiotic therapy and follow-up imaging.',
      patientSummary: 'Your chest X-ray shows some areas of concern in the lower parts of your lungs, which appear to be consistent with a lung infection (pneumonia). This is a common condition that typically responds well to antibiotics. Your doctor will likely prescribe medication and may want to repeat the X-ray in about a week to see how you\'re responding to treatment.',
    },
    {
      id: 'r2',
      agent: 'OncoRAX',
      findings: 'The lungs are clear bilaterally with no acute infiltrates, consolidation, or pleural effusion. The cardiac silhouette is normal in size. The mediastinal contours are within normal limits. No pneumothorax is identified.',
      impression: 'Normal chest X-ray. No acute cardiopulmonary abnormalities detected.',
      differential: [
        'Normal study',
        'Chronic changes (none identified)',
      ],
      recommendations: 'No acute findings. Routine follow-up as clinically indicated.',
      confidence: {
        findings: 0.95,
        impression: 0.94,
        differential: 0.90,
        recommendations: 0.92,
      },
      doctorSummary: 'Chest X-ray is within normal limits. No acute cardiopulmonary abnormalities. No evidence of pneumonia, pleural effusion, or pneumothorax.',
      patientSummary: 'Your chest X-ray looks normal. There are no signs of infection or other problems in your lungs or heart. This is good news!',
    },
  ],
  OncoPathology: [
    {
      id: 'r3',
      agent: 'OncoPathology',
      findings: 'A total of 1,247 cells were annotated across the tissue sample. Three distinct cell clusters were identified: Cluster A (n=523, 42%), Cluster B (n=398, 32%), and Cluster C (n=326, 26%). Cell morphology analysis reveals benign characteristics with no evidence of malignant features. Nuclear-to-cytoplasmic ratios are within normal limits.',
      impression: 'Benign cell morphology with no malignant features identified. The cellular distribution and clustering pattern are consistent with normal tissue architecture. No atypical cells or mitotic figures are present.',
      differential: [
        'Benign tissue (most likely)',
        'Reactive changes',
        'Inflammatory process (less likely)',
      ],
      recommendations: 'Routine follow-up in 6 months is recommended. No immediate intervention required. Continue standard monitoring protocols.',
      confidence: {
        findings: 0.91,
        impression: 0.88,
        differential: 0.85,
        recommendations: 0.87,
      },
      doctorSummary: 'Cell annotation analysis identified 1,247 cells across three distinct clusters. Morphological analysis reveals benign characteristics with no malignant features. Nuclear-to-cytoplasmic ratios are normal. Recommend routine follow-up.',
      patientSummary: 'The analysis of your tissue sample shows normal, healthy cells. There are no signs of any concerning changes. Your doctor will likely recommend a routine check-up in about 6 months to continue monitoring.',
    },
    {
      id: 'r4',
      agent: 'OncoPathology',
      findings: 'A total of 2,103 cells were annotated. Analysis reveals atypical cellular features including increased nuclear-to-cytoplasmic ratios, nuclear pleomorphism, and occasional mitotic figures. Three cell clusters identified with Cluster A showing the most significant atypia (n=892, 42%).',
      impression: 'Atypical cellular features identified, warranting further investigation. The presence of increased nuclear-to-cytoplasmic ratios and nuclear pleomorphism suggests the need for additional diagnostic workup.',
      differential: [
        'Atypical cells requiring further evaluation',
        'Reactive changes (less likely given atypia)',
        'Pre-malignant changes (possible)',
      ],
      recommendations: 'Immediate follow-up with pathology consultation recommended. Consider additional staining and immunohistochemistry studies. Biopsy may be indicated based on clinical correlation.',
      confidence: {
        findings: 0.89,
        impression: 0.86,
        differential: 0.82,
        recommendations: 0.84,
      },
      doctorSummary: 'Cell annotation reveals 2,103 cells with atypical features including increased nuclear-to-cytoplasmic ratios and nuclear pleomorphism. Further diagnostic workup including additional staining and pathology consultation is recommended.',
      patientSummary: 'The analysis of your tissue sample shows some cells that look different from what we\'d normally expect. Your doctor will want to do some additional tests to understand what this means. This doesn\'t necessarily mean there\'s a problem, but it\'s important to investigate further.',
    },
  ],
  rag: [
    {
      id: 'r5',
      agent: 'rag',
      findings: 'Retrieved 12 similar cases from historical database spanning 18 months. Patient history shows progressive improvement over 6-month period with three prior imaging studies. Similar presentation patterns identified in 3 previous cases with comparable demographics and clinical context.',
      impression: 'Longitudinal analysis demonstrates positive treatment response trajectory. Historical comparisons suggest favorable prognosis based on similar case outcomes.',
      differential: [
        'Treatment-responsive condition (most likely)',
        'Chronic stable condition',
        'Progressive improvement pattern',
      ],
      recommendations: 'Continue current treatment protocol. Monitor for sustained improvement. Consider reducing follow-up frequency if improvement continues.',
      confidence: {
        findings: 0.87,
        impression: 0.85,
        differential: 0.82,
        recommendations: 0.83,
      },
      doctorSummary: 'Historical retrieval identified 12 similar cases with comparable presentations. Longitudinal analysis shows progressive improvement over 6 months. Similar cases demonstrated favorable outcomes. Recommend continuing current treatment protocol.',
      patientSummary: 'Looking at your medical history and comparing it to similar cases, your condition has been improving over the past 6 months. This is a positive sign, and your doctor will likely want to continue with your current treatment plan.',
    },
    {
      id: 'r6',
      agent: 'rag',
      findings: 'Retrieved 8 relevant cases from historical database. Patient has limited prior history with only one previous study 12 months ago. Similar presentation identified in 2 cases, both with positive treatment outcomes. No concerning patterns or red flags identified in historical comparison.',
      impression: 'Limited historical data available, but retrieved cases suggest favorable treatment response. No concerning patterns identified in similar cases.',
      differential: [
        'Treatment-responsive condition',
        'Stable chronic condition',
        'Insufficient historical data for strong conclusions',
      ],
      recommendations: 'Continue standard treatment protocol. Establish baseline for future longitudinal comparisons. Routine follow-up recommended.',
      confidence: {
        findings: 0.79,
        impression: 0.76,
        differential: 0.73,
        recommendations: 0.75,
      },
      doctorSummary: 'Historical retrieval found 8 relevant cases with limited patient history. Similar cases showed positive outcomes. No concerning patterns identified. Recommend continuing standard treatment and establishing baseline for future comparisons.',
      patientSummary: 'Your doctor has reviewed your medical history and compared it to similar cases. While there isn\'t a lot of past information available, the similar cases that were found had good outcomes. Your doctor will continue with standard treatment and monitor your progress.',
    },
  ],
}

// Reasoning Bubbles
export const mockReasoning: Record<AgentType, ReasoningBubble[]> = {
  OncoRAX: [
    {
      id: 'rb1',
      agent: 'OncoRAX',
      message: 'Initializing image analysis. Detecting lung fields and identifying anatomical structures.',
      timestamp: '2024-01-15T08:30:15Z',
      type: 'analysis',
    },
    {
      id: 'rb2',
      agent: 'OncoRAX',
      message: 'Detecting opacities in bilateral lower lobes. Analyzing distribution and density patterns.',
      timestamp: '2024-01-15T08:30:32Z',
      type: 'analysis',
    },
    {
      id: 'rb3',
      agent: 'OncoRAX',
      message: 'Evaluating cardiac silhouette and mediastinal contours. No cardiomegaly detected.',
      timestamp: '2024-01-15T08:30:48Z',
      type: 'analysis',
    },
    {
      id: 'rb4',
      agent: 'OncoRAX',
      message: 'Pattern recognition suggests airspace consolidation consistent with pneumonia. Calculating confidence scores.',
      timestamp: '2024-01-15T08:31:05Z',
      type: 'reasoning',
    },
    {
      id: 'rb5',
      agent: 'OncoRAX',
      message: 'Generating structured report with findings, impression, and recommendations. Cross-referencing with clinical guidelines.',
      timestamp: '2024-01-15T08:31:22Z',
      type: 'reasoning',
    },
  ],
  OncoPathology: [
    {
      id: 'rb6',
      agent: 'OncoPathology',
      message: 'Loading tissue sample image. Initializing cell detection algorithm.',
      timestamp: '2024-01-15T14:20:10Z',
      type: 'annotation',
    },
    {
      id: 'rb7',
      agent: 'OncoPathology',
      message: 'Annotating cell boundaries and identifying individual cells. Current count: 523 cells.',
      timestamp: '2024-01-15T14:20:28Z',
      type: 'annotation',
    },
    {
      id: 'rb8',
      agent: 'OncoPathology',
      message: 'Classifying cell types and analyzing morphological features. Identifying cell clusters.',
      timestamp: '2024-01-15T14:20:45Z',
      type: 'annotation',
    },
    {
      id: 'rb9',
      agent: 'OncoPathology',
      message: 'Calculating nuclear-to-cytoplasmic ratios. Assessing for atypical features.',
      timestamp: '2024-01-15T14:21:02Z',
      type: 'analysis',
    },
    {
      id: 'rb10',
      agent: 'OncoPathology',
      message: 'Final cell count: 1,247 cells across 3 distinct clusters. Generating pathology summary.',
      timestamp: '2024-01-15T14:21:19Z',
      type: 'reasoning',
    },
  ],
  rag: [
    {
      id: 'rb11',
      agent: 'rag',
      message: 'Embedding current case query. Preparing semantic search across historical database.',
      timestamp: '2024-01-15T10:15:12Z',
      type: 'retrieval',
    },
    {
      id: 'rb12',
      agent: 'rag',
      message: 'Retrieving similar cases based on clinical presentation and demographics. Found 12 candidate cases.',
      timestamp: '2024-01-15T10:15:28Z',
      type: 'retrieval',
    },
    {
      id: 'rb13',
      agent: 'rag',
      message: 'Analyzing longitudinal patient history. Identifying trends over 6-month period.',
      timestamp: '2024-01-15T10:15:45Z',
      type: 'analysis',
    },
    {
      id: 'rb14',
      agent: 'rag',
      message: 'Cross-referencing retrieved cases with current presentation. Calculating similarity scores.',
      timestamp: '2024-01-15T10:16:02Z',
      type: 'reasoning',
    },
    {
      id: 'rb15',
      agent: 'rag',
      message: 'Generating context-aware recommendations based on historical patterns and similar case outcomes.',
      timestamp: '2024-01-15T10:16:19Z',
      type: 'reasoning',
    },
  ],
}

// Log Entries
export const mockLogs: Record<AgentType, LogEntry[]> = {
  OncoRAX: [
    {
      id: 'l1',
      agent: 'OncoRAX',
      message: 'OncoRAX: Initializing chest X-ray analysis pipeline',
      timestamp: '2024-01-15T08:30:00Z',
      level: 'info',
    },
    {
      id: 'l2',
      agent: 'OncoRAX',
      message: 'OncoRAX: Image preprocessing complete. Resolution: 2048x2048',
      timestamp: '2024-01-15T08:30:05Z',
      level: 'info',
    },
    {
      id: 'l3',
      agent: 'OncoRAX',
      message: 'OncoRAX: Detecting lung fields and anatomical landmarks',
      timestamp: '2024-01-15T08:30:12Z',
      level: 'info',
    },
    {
      id: 'l4',
      agent: 'OncoRAX',
      message: 'OncoRAX: Opacity detection algorithm running',
      timestamp: '2024-01-15T08:30:18Z',
      level: 'info',
    },
    {
      id: 'l5',
      agent: 'OncoRAX',
      message: 'OncoRAX: Bilateral lower lobe opacities detected. Confidence: 0.92',
      timestamp: '2024-01-15T08:30:25Z',
      level: 'info',
    },
    {
      id: 'l6',
      agent: 'OncoRAX',
      message: 'OncoRAX: Analyzing opacity distribution and density patterns',
      timestamp: '2024-01-15T08:30:32Z',
      level: 'info',
    },
    {
      id: 'l7',
      agent: 'OncoRAX',
      message: 'OncoRAX: Cardiac silhouette analysis: Normal',
      timestamp: '2024-01-15T08:30:38Z',
      level: 'info',
    },
    {
      id: 'l8',
      agent: 'OncoRAX',
      message: 'OncoRAX: Pattern recognition: Airspace consolidation consistent with pneumonia',
      timestamp: '2024-01-15T08:30:45Z',
      level: 'info',
    },
    {
      id: 'l9',
      agent: 'OncoRAX',
      message: 'OncoRAX: Cross-referencing with clinical guidelines and differential diagnoses',
      timestamp: '2024-01-15T08:30:52Z',
      level: 'info',
    },
    {
      id: 'l10',
      agent: 'OncoRAX',
      message: 'OncoRAX: Report generation complete. Final confidence: 0.89',
      timestamp: '2024-01-15T08:31:00Z',
      level: 'info',
    },
  ],
  OncoPathology: [
    {
      id: 'l11',
      agent: 'OncoPathology',
      message: 'OncoPathology: Loading tissue sample image for cell annotation',
      timestamp: '2024-01-15T14:20:00Z',
      level: 'info',
    },
    {
      id: 'l12',
      agent: 'OncoPathology',
      message: 'OncoPathology: Initializing cell detection algorithm',
      timestamp: '2024-01-15T14:20:08Z',
      level: 'info',
    },
    {
      id: 'l13',
      agent: 'OncoPathology',
      message: 'OncoPathology: Detecting cell boundaries and nuclei',
      timestamp: '2024-01-15T14:20:15Z',
      level: 'info',
    },
    {
      id: 'l14',
      agent: 'OncoPathology',
      message: 'OncoPathology: Annotating cells... Current count: 523',
      timestamp: '2024-01-15T14:20:22Z',
      level: 'info',
    },
    {
      id: 'l15',
      agent: 'OncoPathology',
      message: 'OncoPathology: Classifying cell types and morphological features',
      timestamp: '2024-01-15T14:20:30Z',
      level: 'info',
    },
    {
      id: 'l16',
      agent: 'OncoPathology',
      message: 'OncoPathology: Identifying cell clusters... 3 distinct clusters found',
      timestamp: '2024-01-15T14:20:37Z',
      level: 'info',
    },
    {
      id: 'l17',
      agent: 'OncoPathology',
      message: 'OncoPathology: Calculating nuclear-to-cytoplasmic ratios',
      timestamp: '2024-01-15T14:20:44Z',
      level: 'info',
    },
    {
      id: 'l18',
      agent: 'OncoPathology',
      message: 'OncoPathology: Assessing for atypical features... None detected',
      timestamp: '2024-01-15T14:20:51Z',
      level: 'info',
    },
    {
      id: 'l19',
      agent: 'OncoPathology',
      message: 'OncoPathology: Final cell count: 1,247 cells. Generating pathology summary',
      timestamp: '2024-01-15T14:20:58Z',
      level: 'info',
    },
    {
      id: 'l20',
      agent: 'OncoPathology',
      message: 'OncoPathology: Analysis complete. Confidence: 0.88',
      timestamp: '2024-01-15T14:21:05Z',
      level: 'info',
    },
  ],
  rag: [
    {
      id: 'l21',
      agent: 'rag',
      message: 'RAG: Embedding current case query for semantic search',
      timestamp: '2024-01-15T10:15:00Z',
      level: 'info',
    },
    {
      id: 'l22',
      agent: 'rag',
      message: 'RAG: Query embedding complete. Vector dimension: 768',
      timestamp: '2024-01-15T10:15:08Z',
      level: 'info',
    },
    {
      id: 'l23',
      agent: 'rag',
      message: 'RAG: Searching historical database... Found 12 candidate cases',
      timestamp: '2024-01-15T10:15:15Z',
      level: 'info',
    },
    {
      id: 'l24',
      agent: 'rag',
      message: 'RAG: Calculating similarity scores for retrieved cases',
      timestamp: '2024-01-15T10:15:22Z',
      level: 'info',
    },
    {
      id: 'l25',
      agent: 'rag',
      message: 'RAG: Retrieving longitudinal patient history from database',
      timestamp: '2024-01-15T10:15:30Z',
      level: 'info',
    },
    {
      id: 'l26',
      agent: 'rag',
      message: 'RAG: Analyzing trends over 6-month period',
      timestamp: '2024-01-15T10:15:37Z',
      level: 'info',
    },
    {
      id: 'l27',
      agent: 'rag',
      message: 'RAG: Cross-referencing retrieved cases with current presentation',
      timestamp: '2024-01-15T10:15:44Z',
      level: 'info',
    },
    {
      id: 'l28',
      agent: 'rag',
      message: 'RAG: Similarity analysis complete. Top match: 0.87 similarity score',
      timestamp: '2024-01-15T10:15:51Z',
      level: 'info',
    },
    {
      id: 'l29',
      agent: 'rag',
      message: 'RAG: Generating context-aware recommendations based on historical patterns',
      timestamp: '2024-01-15T10:15:58Z',
      level: 'info',
    },
    {
      id: 'l30',
      agent: 'rag',
      message: 'RAG: Retrieval and analysis complete. Confidence: 0.85',
      timestamp: '2024-01-15T10:16:05Z',
      level: 'info',
    },
  ],
}

// Metrics
function generateDateRange(days: number): string[] {
  const dates: string[] = []
  const today = new Date()
  for (let i = days - 1; i >= 0; i--) {
    const date = new Date(today)
    date.setDate(date.getDate() - i)
    dates.push(date.toISOString().split('T')[0])
  }
  return dates
}

export const mockMetrics: Record<AgentType, Metrics> = {
  OncoRAX: {
    agent: 'OncoRAX',
    accuracy: generateDateRange(30).map((date, i) => ({
      date,
      value: 85 + Math.random() * 10 + (i % 7) * 0.5, // 85-95% range with slight trend
    })),
    retrievalConfidence: 0.89,
    responseTime: generateDateRange(30).map((date) => ({
      date,
      value: 1200 + Math.random() * 400, // 1200-1600ms
    })),
  },
  OncoPathology: {
    agent: 'OncoPathology',
    accuracy: generateDateRange(30).map((date, i) => ({
      date,
      value: 88 + Math.random() * 7 + (i % 5) * 0.3, // 88-95% range
    })),
    retrievalConfidence: 0.88,
    responseTime: generateDateRange(30).map((date) => ({
      date,
      value: 1800 + Math.random() * 600, // 1800-2400ms
    })),
  },
  rag: {
    agent: 'rag',
    accuracy: generateDateRange(30).map((date, i) => ({
      date,
      value: 82 + Math.random() * 8 + (i % 6) * 0.4, // 82-90% range
    })),
    retrievalConfidence: 0.85,
    responseTime: generateDateRange(30).map((date) => ({
      date,
      value: 2500 + Math.random() * 800, // 2500-3300ms
    })),
  },
}

// Timelines
export const mockTimelines: Record<AgentType, TimelineNode[]> = {
  OncoRAX: [
    {
      agent: 'OncoRAX',
      timestamp: '2024-01-15T08:30:00Z',
      status: 'completed',
      output: 'Image analysis initiated',
    },
    {
      agent: 'rag',
      timestamp: '2024-01-15T08:30:30Z',
      status: 'completed',
      output: 'Historical comparison retrieved',
    },
    {
      agent: 'OncoRAX',
      timestamp: '2024-01-15T08:31:00Z',
      status: 'completed',
      output: 'Final report generated',
    },
  ],
  OncoPathology: [
    {
      agent: 'OncoPathology',
      timestamp: '2024-01-15T14:20:00Z',
      status: 'completed',
      output: 'Cell annotation initiated',
    },
    {
      agent: 'rag',
      timestamp: '2024-01-15T14:20:30Z',
      status: 'completed',
      output: 'Historical pathology data retrieved',
    },
    {
      agent: 'OncoPathology',
      timestamp: '2024-01-15T14:21:00Z',
      status: 'completed',
      output: 'Pathology summary complete',
    },
  ],
  rag: [
    {
      agent: 'rag',
      timestamp: '2024-01-15T10:15:00Z',
      status: 'completed',
      output: 'Query embedding generated',
    },
    {
      agent: 'OncoRAX',
      timestamp: '2024-01-15T10:15:20Z',
      status: 'completed',
      output: 'Cross-referencing imaging data',
    },
    {
      agent: 'rag',
      timestamp: '2024-01-15T10:16:00Z',
      status: 'completed',
      output: 'Context-aware recommendations generated',
    },
  ],
}

// Helper function to get current patient (default to first)
export function getCurrentPatient(): Patient {
  return mockPatients[0]
}

// Helper function to get report for agent
export function getReportForAgent(agent: AgentType, patientId?: string): Report {
  return mockReports[agent][0] // For MVP, return first report
}

// Helper function to get reasoning for agent
export function getReasoningForAgent(agent: AgentType): ReasoningBubble[] {
  return mockReasoning[agent]
}

// Helper function to get logs for agent
export function getLogsForAgent(agent: AgentType): LogEntry[] {
  return mockLogs[agent]
}

// Helper function to get metrics for agent
export function getMetricsForAgent(agent: AgentType): Metrics {
  return mockMetrics[agent]
}

// Helper function to get timeline for agent
export function getTimelineForAgent(agent: AgentType): TimelineNode[] {
  return mockTimelines[agent]
}


