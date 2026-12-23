import { MotionConfig } from 'framer-motion';
import { Navbar } from './components/Navbar';
import { HeroSection } from './sections/HeroSection';
import { GlanceStrip } from './sections/GlanceStrip';
import { ProblemSection } from './sections/ProblemSection';
import { PipelineSection } from './sections/PipelineSection';
import { LlvmIrSection } from './sections/LlvmIrSection';
import { DualParserSection } from './sections/DualParserSection';
import { CfgSection } from './sections/CfgSection';
import { FeatureSection } from './sections/FeatureSection';
import { TaxonomySection } from './sections/TaxonomySection';
import { BoilerplateSection } from './sections/BoilerplateSection';
import { MlSection } from './sections/MlSection';
import { OptimizationSection } from './sections/OptimizationSection';
import { ExtendedSection } from './sections/ExtendedSection';
import { LimitationsSection } from './sections/LimitationsSection';
import { ReproSection } from './sections/ReproSection';
import { CreditsFooter } from './sections/CreditsFooter';

export function App() {
  return (
    <MotionConfig reducedMotion="user">
      <Navbar />
      <main>
        <HeroSection />
        <GlanceStrip />
        <ProblemSection />
        <PipelineSection />
        <LlvmIrSection />
        <DualParserSection />
        <CfgSection />
        <FeatureSection />
        <TaxonomySection />
        <BoilerplateSection />
        <MlSection />
        <OptimizationSection />
        <ExtendedSection />
        <LimitationsSection />
        <ReproSection />
        <CreditsFooter />
      </main>
    </MotionConfig>
  );
}

export default App;
