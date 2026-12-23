import rawData from './projectData.json';
import type { ProjectData } from '../types';

export const projectData = rawData as unknown as ProjectData;

export const REPO_URL = projectData.meta.repoUrl;
export const REPO_BLOB = `${REPO_URL}/blob/main`;
export const REPORT_URL = `${REPO_BLOB}/${projectData.meta.reportPdf}`;
export const REPORT_RAW_URL = `https://github.com/rakshit-737/llvm-ir-code-clone-detection/raw/main/${projectData.meta.reportPdf}`;
