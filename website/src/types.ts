export interface ProgramCfgNode {
  id: string;
  num_instructions: number;
  terminator: string;
}

export interface ProgramCfgEdge {
  source: string;
  target: string;
  opcode: string;
}

export interface FunctionCfg {
  function_name: string;
  is_main: number;
  num_basic_blocks: number;
  num_cfg_edges: number;
  num_conditional_branches: number;
  num_unconditional_branches: number;
  num_return_blocks: number;
  total_predecessors: number;
  total_successors: number;
  cfg_density: number;
  max_out_degree: number;
  max_in_degree: number;
  cyclomatic_complexity: number;
  entry_block: string | null;
  nodes: ProgramCfgNode[];
  edges: ProgramCfgEdge[];
}

export interface ProgramCfgModule {
  program_id: string;
  file_name: string;
  functions: FunctionCfg[];
}

export interface ProgramEntry {
  id: string;
  cFile: string;
  llFile: string;
  label: string;
  operation: string;
  cloneRole: string;
  coreFn: string;
  sampleOutput: string;
  cSource: string;
  irO0Core: string;
  irO0Module: string;
  irO2Core: string;
  irO2Module: string;
  cfgO0: ProgramCfgModule;
  cfgO2: ProgramCfgModule;
}

export interface PairRecord {
  pair_id: string;
  program_a: string;
  program_b: string;
  label: number;
  clone_type: string;
  reason: string;
  cosine_sim_instructions: number;
  cosine_sim_semantic: number;
  cosine_sim_freq: number;
  cosine_sim_cfg: number;
  cosine_sim_hybrid: number;
  euclidean_dist_instructions: number;
  euclidean_dist_semantic: number;
  euclidean_dist_cfg: number;
  euclidean_dist_hybrid: number;
  manhattan_dist_instructions: number;
  manhattan_dist_semantic: number;
  manhattan_dist_cfg: number;
  manhattan_dist_hybrid: number;
  jaccard_sim_opcodes: number;
  jaccard_sim_semantic: number;
  cfg_structural_similarity: number;
  hybrid_similarity_score: number;
  abs_diff_num_basic_blocks: number;
  abs_diff_num_cfg_edges: number;
  abs_diff_num_conditional_branches: number;
  abs_diff_num_unconditional_branches: number;
  abs_diff_cyclomatic_complexity: number;
  abs_diff_cfg_density: number;
  [key: string]: string | number;
}

export interface ModelMetricRow {
  model: string;
  evaluation?: string;
  feature_view?: string;
  num_features?: number;
  protocol?: string;
  opt_level?: string;
  n_eval: number;
  tp: number;
  tn: number;
  fp: number;
  fn: number;
  accuracy: number;
  acc_ci95_low: number;
  acc_ci95_high: number;
  precision: number;
  recall: number;
  f1_score: number;
  specificity: number | null;
  roc_auc: number | null;
  fpr: number | null;
  fnr: number | null;
}

export interface DisjointFoldPred {
  model: string;
  held_out_family: string;
  pair_id: string;
  program_a: string;
  program_b: string;
  train_size: number;
  y_true: number;
  y_pred: number;
  prob_clone: number;
  correct: number;
}

export interface FeatureImportanceRow {
  model: string;
  feature: string;
  importance_type: string;
  value: number;
  abs_value: number;
}

export interface ParserValidationFile {
  file: string;
  program_id: string;
  llvmlite_available: boolean;
  llvmlite_backend: string;
  exact_match: boolean;
  llvmlite_total: number;
  textual_total: number;
  llvmlite_blocks: number;
  textual_blocks: number;
  differences: Record<string, { llvmlite: number; textual: number }>;
}

export interface CollisionRecord {
  id: string;
  family: string;
  note: string;
  o0: { sub: number; icmp: number; br: number; call: number; ret: number; total: number; coreIr: string };
  o2: { sub: number; icmp: number; br: number; call: number; ret: number; total: number; coreIr: string };
}

export interface ProjectData {
  meta: {
    repoUrl: string;
    reportPdf: string;
    author: string;
    regNo: string;
    institution: string;
    course: string;
    assignment: string;
    randomSeed: number;
    clangVersion: string;
    pythonVersion: string;
    compilerFlagsO0: string;
    compilerFlagsO2: string;
    llvmliteVersion: string;
    sklearnVersion: string;
    networkxVersion: string;
    pandasVersion: string;
    coreInstructions: string[];
    extendedInstructions: string[];
    semanticInstructions: string[];
    cfgMetrics: string[];
    featureViews: Record<string, string[]>;
  };
  parserValidation: {
    o0: { all_parsers_agreed: boolean; num_files: number; files: ParserValidationFile[] };
    o2: { all_parsers_agreed: boolean; num_files: number; files: ParserValidationFile[] };
  };
  programs: ProgramEntry[];
  features: {
    instructionO0: Record<string, string | number>[];
    instructionO2: Record<string, string | number>[];
    instructionByFnO0: Record<string, string | number>[];
    cfgO0: Record<string, string | number>[];
    cfgO2: Record<string, string | number>[];
    hybridO0: Record<string, string | number>[];
    hybridO2: Record<string, string | number>[];
  };
  pairs: {
    o0: PairRecord[];
    o2: PairRecord[];
  };
  ml: {
    loocv: ModelMetricRow[];
    loocvPredictions: Record<string, string | number>[];
    programDisjoint: ModelMetricRow[];
    programDisjointFolds: DisjointFoldPred[];
    ablation: ModelMetricRow[];
    all28Diagnostic: ModelMetricRow[];
    featureImportances: FeatureImportanceRow[];
    methodologicalNote: string;
  };
  extended: {
    summary: {
      note: string;
      num_programs: number;
      num_families: number;
      families: string[];
      num_pairs: number;
      num_positive_pairs: number;
      num_negative_pairs: number;
      semantic_equivalence_verified: boolean;
    };
    modelComparison: ModelMetricRow[];
    strictUnseenFamily: ModelMetricRow[];
    collisions: CollisionRecord[];
  };
  pipelineSnippets: Record<string, string>;
  irMetadata: {
    o0: { cFile: string; bytes: number; lines: number; valid: boolean }[];
    o2: { cFile: string; bytes: number; lines: number; valid: boolean }[];
  };
}
