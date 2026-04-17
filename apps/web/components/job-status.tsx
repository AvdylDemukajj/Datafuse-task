"use client";

import {
  Badge,
  Box,
  Code,
  Divider,
  Heading,
  HStack,
  Progress,
  SimpleGrid,
  Stat,
  StatHelpText,
  StatLabel,
  StatNumber,
  Table,
  TableContainer,
  Tbody,
  Td,
  Text,
  Th,
  Thead,
  Tr,
  VStack,
} from "@chakra-ui/react";
import { AnimatePresence } from "framer-motion";

import { MotionBox } from "@/components/motion";
import type { JobStatusResponse } from "@/lib/types";

const panelSx = {
  borderRadius: "2xl",
  borderWidth: "1px",
  borderColor: "whiteAlpha.200",
  bg: "linear-gradient(165deg, rgba(15, 23, 42, 0.72) 0%, rgba(15, 23, 42, 0.55) 100%)",
  backdropFilter: "blur(16px)",
  boxShadow: "0 0 0 1px rgba(255,255,255,0.04), 0 20px 40px -20px rgba(0,0,0,0.45)",
};

export function JobStatus({ job }: { job: JobStatusResponse | null }) {
  if (!job) {
    return (
      <MotionBox
        data-testid="job-status"
        {...panelSx}
        p={8}
        initial={{ opacity: 0, scale: 0.98 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ type: "spring", stiffness: 320, damping: 28 }}
      >
        <Text color="whiteAlpha.600" textAlign="center">
          Submit a job to see live status and progress.
        </Text>
      </MotionBox>
    );
  }

  const pct =
    job.progress.total === 0 ? 0 : Math.min(100, Math.round((job.progress.completed / job.progress.total) * 100));

  const badgeScheme =
    job.status === "failed"
      ? "red"
      : job.status === "succeeded"
        ? "green"
        : job.status === "running"
          ? "orange"
          : "gray";

  return (
    <MotionBox
      data-testid="job-status"
      {...panelSx}
      overflow="hidden"
      borderLeftWidth="4px"
      borderLeftColor="cyan.400"
      layout
      transition={{ type: "spring", stiffness: 350, damping: 30 }}
    >
      <VStack align="stretch" spacing={6} p={{ base: 6, md: 8 }}>
        <HStack justify="space-between" flexWrap="wrap" gap={3}>
          <Heading size="md" color="white" letterSpacing="-0.02em">
            Job status
          </Heading>
          <AnimatePresence mode="wait">
            <MotionBox
              key={job.status}
              initial={{ opacity: 0, scale: 0.9, y: -4 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.95 }}
              transition={{ duration: 0.24 }}
            >
              <Badge data-testid="job-status-badge" colorScheme={badgeScheme} fontSize="0.85em" px={3} py={1} borderRadius="full">
                {job.status}
              </Badge>
            </MotionBox>
          </AnimatePresence>
        </HStack>

        <Box>
          <Text fontSize="xs" color="whiteAlpha.500" fontWeight="medium" textTransform="uppercase" letterSpacing="wide" mb={1}>
            Job ID
          </Text>
          <Code
            display="block"
            w="100%"
            p={3}
            borderRadius="lg"
            fontSize="sm"
            whiteSpace="pre-wrap"
            wordBreak="break-all"
            bg="blackAlpha.500"
            color="cyan.100"
            borderWidth="1px"
            borderColor="whiteAlpha.150"
          >
            {job.jobId}
          </Code>
        </Box>

        <SimpleGrid columns={{ base: 1, sm: 3 }} spacing={4}>
          <MotionBox
            animate={job.status === "running" ? { y: [0, -2, 0] } : { y: 0 }}
            transition={{ duration: 1.2, repeat: job.status === "running" ? Infinity : 0 }}
          >
            <Stat px={4} py={3} bg="whiteAlpha.50" borderRadius="xl" borderWidth="1px" borderColor="whiteAlpha.100">
              <StatLabel color="whiteAlpha.700">Progress</StatLabel>
              <StatNumber fontSize="2xl" color="white">
                {job.progress.completed}/{job.progress.total}
              </StatNumber>
              <StatHelpText mb={0} color="whiteAlpha.500">
                subtasks
              </StatHelpText>
            </Stat>
          </MotionBox>
          {job.result ? (
            <MotionBox
              key={job.result.sum}
              initial={{ opacity: 0.7, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.25 }}
            >
              <Stat
                px={4}
                py={3}
                bg="linear-gradient(135deg, rgba(6, 182, 212, 0.15) 0%, rgba(139, 92, 246, 0.1) 100%)"
                borderRadius="xl"
                borderWidth="1px"
                borderColor="cyan.600"
              >
                <StatLabel color="cyan.200">Sum</StatLabel>
                <StatNumber fontSize="2xl" color="cyan.200">
                  {job.result.sum}
                </StatNumber>
                <StatHelpText mb={0} color="whiteAlpha.600">
                  aggregate
                </StatHelpText>
              </Stat>
            </MotionBox>
          ) : (
            <Stat px={4} py={3} bg="whiteAlpha.50" borderRadius="xl" borderWidth="1px" borderColor="whiteAlpha.100">
              <StatLabel color="whiteAlpha.700">Sum</StatLabel>
              <StatNumber fontSize="xl" color="whiteAlpha.400">
                —
              </StatNumber>
            </Stat>
          )}
        </SimpleGrid>

        <Box>
          <Text fontSize="sm" fontWeight="medium" color="whiteAlpha.700" mb={2}>
            Progress bar
          </Text>
          <Progress
            value={pct}
            size="sm"
            colorScheme="cyan"
            borderRadius="full"
            hasStripe={job.status === "running"}
            isAnimated={job.status === "running"}
            sx={{
              "& > div:first-of-type": {
                transition: "width 0.45s cubic-bezier(0.4, 0, 0.2, 1)",
                boxShadow: pct > 0 ? "0 0 14px rgba(34,211,238,0.45)" : "none",
              },
            }}
          />
        </Box>

        <AnimatePresence>
          {job.error ? (
            <MotionBox
              key="job-err"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -6 }}
              transition={{ duration: 0.2 }}
              bg="red.900"
              opacity={0.9}
              borderRadius="lg"
              p={4}
              borderWidth="1px"
              borderColor="red.500"
            >
              <Text fontWeight="bold" color="red.100" mb={1}>
                Error
              </Text>
              <Code display="block" whiteSpace="pre-wrap" color="red.50" bg="transparent" p={0}>
                {job.error}
              </Code>
            </MotionBox>
          ) : null}
        </AnimatePresence>

        {job.result ? (
          <Box>
            <Text fontWeight="semibold" color="whiteAlpha.900" mb={2}>
              Processed values
            </Text>
            <Code
              display="block"
              p={4}
              borderRadius="lg"
              fontSize="sm"
              maxH="160px"
              overflowY="auto"
              bg="blackAlpha.500"
              color="gray.100"
              borderWidth="1px"
              borderColor="whiteAlpha.150"
            >
              {JSON.stringify(job.result.items)}
            </Code>
          </Box>
        ) : null}

        {job.tasks && job.tasks.length > 0 ? (
          <>
            <Divider borderColor="whiteAlpha.200" />
            <Box>
              <Text fontWeight="semibold" color="whiteAlpha.900" mb={3}>
                Subtasks (Celery)
              </Text>
              <TableContainer borderWidth="1px" borderColor="whiteAlpha.150" borderRadius="lg" bg="blackAlpha.300">
                <Table size="sm">
                  <Thead bg="whiteAlpha.100">
                    <Tr>
                      <Th color="whiteAlpha.800">#</Th>
                      <Th color="whiteAlpha.800">Task ID</Th>
                      <Th color="whiteAlpha.800">Status</Th>
                      <Th isNumeric color="whiteAlpha.800">
                        Output
                      </Th>
                    </Tr>
                  </Thead>
                  <Tbody>
                    {job.tasks
                      .slice()
                      .sort((a, b) => a.index - b.index)
                      .map((t) => (
                        <Tr key={t.taskId} _hover={{ bg: "whiteAlpha.50" }}>
                          <Td color="whiteAlpha.900">{t.index}</Td>
                          <Td>
                            <Code fontSize="xs" bg="blackAlpha.400" color="cyan.100">
                              {t.taskId}
                            </Code>
                          </Td>
                          <Td color="whiteAlpha.800">{t.status}</Td>
                          <Td isNumeric color="whiteAlpha.900">
                            {t.output ?? "—"}
                          </Td>
                        </Tr>
                      ))}
                  </Tbody>
                </Table>
              </TableContainer>
            </Box>
          </>
        ) : null}
      </VStack>
    </MotionBox>
  );
}
