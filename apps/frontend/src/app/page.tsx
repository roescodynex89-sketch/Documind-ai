import { LandingNavbar } from "@/components/landing/landing-navbar";
import { LandingHero } from "@/components/landing/landing-hero";
import { LandingHowItWorks } from "@/components/landing/landing-how-it-works";
import { LandingFeatures } from "@/components/landing/landing-features";
import { LandingTechStack } from "@/components/landing/landing-tech-stack";
import { LandingDemoPreview } from "@/components/landing/landing-demo-preview";
import { LandingFooter } from "@/components/landing/landing-footer";

export default function HomePage() {
  return (
    <>
      <LandingNavbar />
      <main>
        <LandingHero />
        <LandingHowItWorks />
        <LandingFeatures />
        <LandingTechStack />
        <LandingDemoPreview />
      </main>
      <LandingFooter />
    </>
  );
}