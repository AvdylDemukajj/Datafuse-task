"use client";

import {
  Alert,
  AlertIcon,
  Box,
  Button,
  Container,
  Heading,
  HStack,
  Link,
  SimpleGrid,
  Text,
  VStack,
} from "@chakra-ui/react";
import { ExternalLinkIcon } from "@chakra-ui/icons";
import { AnimatePresence } from "framer-motion";
import { useEffect, useRef, useState } from "react";

import { JobForm } from "@/components/job-form";
import { JobStatus } from "@/components/job-status";
import { MotionBox, MotionVStack } from "@/components/motion";
import { getJob } from "@/lib/api";
import type { JobStatusResponse } from "@/lib/types";

function databaseUiUrl(): string {
  return process.env.NEXT_PUBLIC_DATABASE_UI_URL ?? "http://localhost:8080";
}

function isTerminal(status: JobStatusResponse["status"]) {
  return status === "succeeded" || status === "failed";
}

const stagger = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.07, delayChildren: 0.06 },
  },
};

const rise = {
  hidden: { opacity: 0, y: 28 },
  show: {
    opacity: 1,
    y: 0,
    transition: { type: "spring" as const, stiffness: 380, damping: 28 },
  },
};

export default function HomePage() {
  const [jobId, setJobId] = useState<string | null>(null);
  const [job, setJob] = useState<JobStatusResponse | null>(null);
  const [pollError, setPollError] = useState<string | null>(null);
  const timerRef = useRef<number | null>(null);
  const [lastUpdatedAt, setLastUpdatedAt] = useState<string | null>(null);

  useEffect(() => {
    const persistedJobId = window.localStorage.getItem("datafuse:lastJobId");
    if (persistedJobId) {
      setJobId(persistedJobId);
    }
  }, []);

  useEffect(() => {
    if (!jobId) {
      window.localStorage.removeItem("datafuse:lastJobId");
      return;
    }
    window.localStorage.setItem("datafuse:lastJobId", jobId);
  }, [jobId]);

  useEffect(() => {
    if (!jobId) return;
    const activeJobId: string = jobId;

    let cancelled = false;

    async function tick() {
      try {
        const latest = await getJob(activeJobId);
        if (cancelled) return;
        setPollError(null);
        setJob(latest);
        setLastUpdatedAt(new Date().toISOString());
        if (isTerminal(latest.status)) {
          if (timerRef.current) window.clearInterval(timerRef.current);
          timerRef.current = null;
        }
      } catch (err) {
        if (cancelled) return;
        setPollError(err instanceof Error ? err.message : "Failed to poll job status");
      }
    }

    void tick();
    timerRef.current = window.setInterval(() => void tick(), 1200);

    return () => {
      cancelled = true;
      if (timerRef.current) window.clearInterval(timerRef.current);
      timerRef.current = null;
    };
  }, [jobId]);

  const dbUi = databaseUiUrl();

  return (
    <Box as="main" py={{ base: 6, md: 10 }} px={4} overflow="hidden">
      <Container maxW="container.xl">
        <MotionVStack align="stretch" spacing={{ base: 8, md: 10 }} variants={stagger} initial="hidden" animate="show">
          <MotionBox variants={rise}>
            <Box
              borderRadius="2xl"
              borderWidth="1px"
              borderColor="whiteAlpha.200"
              bg="whiteAlpha.50"
              backdropFilter="blur(12px)"
              px={{ base: 6, md: 8 }}
              py={{ base: 6, md: 7 }}
            >
              <Heading size="lg" color="white" letterSpacing="-0.03em" mb={3}>
                Datafuse
              </Heading>
              <Text fontSize="md" color="whiteAlpha.800" maxW="3xl" lineHeight="tall">
                Submit numbers, choose an operation, and follow the job live. Results remain available after page refresh so
                your last computation does not disappear.
              </Text>
              {jobId ? (
                <HStack mt={4} spacing={3} flexWrap="wrap">
                  <Button
                    size="sm"
                    variant="outline"
                    colorScheme="cyan"
                    onClick={() => {
                      setJobId(null);
                      setJob(null);
                      setPollError(null);
                      setLastUpdatedAt(null);
                    }}
                  >
                    Clear last job
                  </Button>
                  {lastUpdatedAt ? (
                    <Text fontSize="xs" color="whiteAlpha.600">
                      Last update: {new Date(lastUpdatedAt).toLocaleTimeString()}
                    </Text>
                  ) : null}
                </HStack>
              ) : null}
            </Box>
          </MotionBox>

          <SimpleGrid columns={{ base: 1, lg: 2 }} spacing={8} alignItems="start">
            <MotionBox variants={rise} whileHover={{ y: -4 }} transition={{ type: "spring", stiffness: 400, damping: 25 }}>
              <JobForm
                onJobCreated={(id) => {
                  setJobId(id);
                  setJob(null);
                  setPollError(null);
                }}
              />
            </MotionBox>
            <MotionVStack align="stretch" spacing={4} variants={rise}>
              <AnimatePresence mode="wait">
                {pollError ? (
                  <MotionBox
                    key="poll-err"
                    initial={{ opacity: 0, x: 16 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -12 }}
                    transition={{ duration: 0.25 }}
                  >
                    <Alert status="error" borderRadius="xl" variant="solid" data-testid="poll-error">
                      <AlertIcon />
                      {pollError}
                    </Alert>
                  </MotionBox>
                ) : null}
              </AnimatePresence>
              <MotionBox layout transition={{ type: "spring", stiffness: 350, damping: 30 }}>
                <JobStatus job={job} />
              </MotionBox>
            </MotionVStack>
          </SimpleGrid>

          <MotionBox variants={rise}>
            <Box
              position="relative"
              borderRadius="3xl"
              overflow="hidden"
              borderWidth="1px"
              borderColor="whiteAlpha.200"
              bg="linear-gradient(135deg, rgba(17, 27, 46, 0.92) 0%, rgba(15, 23, 42, 0.88) 100%)"
              backdropFilter="blur(20px)"
              boxShadow="0 0 0 1px rgba(255,255,255,0.06), 0 25px 50px -12px rgba(0,0, 0, 0.5)"
              px={{ base: 6, md: 12 }}
              py={{ base: 8, md: 10 }}
            >
              <Box
                position="absolute"
                top="-40%"
                right="-20%"
                w="60%"
                h="80%"
                bg="cyan.500"
                opacity={0.07}
                filter="blur(80px)"
                pointerEvents="none"
                borderRadius="full"
              />
              <Box position="relative" zIndex={1}>
                <Text
                  fontSize="xs"
                  fontWeight="bold"
                  letterSpacing="0.2em"
                  textTransform="uppercase"
                  bgGradient="linear(to-r, cyan.300, violet.300)"
                  bgClip="text"
                  mb={3}
                >
                  FastAPI · Celery · PostgreSQL · Redis
                </Text>
                <Heading
                  size={{ base: "xl", md: "2xl" }}
                  lineHeight="1.1"
                  mb={3}
                  bgGradient="linear(to-br, white, whiteAlpha.800)"
                  bgClip="text"
                >
                  Live compute pipeline
                </Heading>
                <Text fontSize={{ base: "md", md: "lg" }} color="whiteAlpha.700" maxW="2xl" mb={6} lineHeight="tall">
                  Parallel Celery workers process your input while progress and totals stream back to this UI in near
                  real-time.
                </Text>

                <Link
                  href={dbUi}
                  isExternal
                  color="whiteAlpha.900"
                  fontWeight="medium"
                  display="inline-flex"
                  alignItems="center"
                  gap={1}
                  w="fit-content"
                  _hover={{ color: "cyan.300" }}
                >
                  Open pgweb (PostgreSQL) <ExternalLinkIcon />
                </Link>
              </Box>
            </Box>
          </MotionBox>
        </MotionVStack>
      </Container>
    </Box>
  );
}
