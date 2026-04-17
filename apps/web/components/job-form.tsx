"use client";

import {
  Box,
  Button,
  FormControl,
  FormHelperText,
  FormLabel,
  Heading,
  HStack,
  Input,
  Select,
  Text,
  VStack,
} from "@chakra-ui/react";
import { AnimatePresence } from "framer-motion";
import { useMemo, useState } from "react";

import { MotionBox } from "@/components/motion";
import { createJob } from "@/lib/api";

function parseNumbers(raw: string): number[] {
  const parts = raw
    .split(/[,\s]+/g)
    .map((p) => p.trim())
    .filter(Boolean);

  const nums = parts.map((p) => Number(p));
  if (nums.some((n) => Number.isNaN(n))) {
    throw new Error("All values must be numbers");
  }
  if (nums.length < 1) {
    throw new Error("Provide at least one number");
  }
  if (nums.length > 50) {
    throw new Error("Too many numbers (max 50)");
  }
  return nums;
}

const panelSx = {
  borderRadius: "2xl",
  borderWidth: "1px",
  borderColor: "whiteAlpha.200",
  bg: "linear-gradient(165deg, rgba(15, 23, 42, 0.72) 0%, rgba(15, 23, 42, 0.55) 100%)",
  backdropFilter: "blur(16px)",
  boxShadow: "0 0 0 1px rgba(255,255,255,0.04), 0 20px 40px -20px rgba(0,0,0,0.45)",
};

export function JobForm({
  onJobCreated,
  disabled,
}: {
  onJobCreated: (jobId: string) => void;
  disabled?: boolean;
}) {
  const [numbers, setNumbers] = useState("1,2,3,4");
  const [operation, setOperation] = useState<"square" | "double">("square");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const operationLabel = useMemo(() => (operation === "square" ? "Square (n²)" : "Double (2n)"), [operation]);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const parsed = parseNumbers(numbers);
      const res = await createJob({ numbers: parsed, operation });
      onJobCreated(res.jobId);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  return (
    <MotionBox as="form" onSubmit={onSubmit} {...panelSx} p={{ base: 6, md: 8 }}>
      <VStack align="stretch" spacing={6}>
        <Heading size="md" color="white" letterSpacing="-0.02em">
          Create a new job
        </Heading>

        <FormControl isRequired>
          <FormLabel color="whiteAlpha.800">Numbers</FormLabel>
          <Input
            data-testid="numbers-input"
            name="numbers"
            value={numbers}
            onChange={(e) => setNumbers(e.target.value)}
            isDisabled={disabled || loading}
            placeholder="e.g. 1, 2, 3, 4"
            size="lg"
          />
          <FormHelperText color="whiteAlpha.500">Separate with commas or spaces (max 50 numbers).</FormHelperText>
        </FormControl>

        <FormControl>
          <FormLabel color="whiteAlpha.800">Operation</FormLabel>
          <Select
            value={operation}
            onChange={(e) => setOperation(e.target.value as "square" | "double")}
            isDisabled={disabled || loading}
            size="lg"
          >
            <option value="square">square (n²)</option>
            <option value="double">double (2n)</option>
          </Select>
          <FormHelperText color="whiteAlpha.500">{operationLabel}</FormHelperText>
        </FormControl>

        <AnimatePresence mode="wait">
          {error ? (
            <MotionBox
              key={error}
              initial={{ opacity: 0, height: 0, marginTop: -8 }}
              animate={{ opacity: 1, height: "auto", marginTop: 0 }}
              exit={{ opacity: 0, height: 0, marginTop: -8 }}
              transition={{ duration: 0.22, ease: [0.4, 0, 0.2, 1] }}
              overflow="hidden"
            >
              <Box
                bg="red.900"
                opacity={0.85}
                borderRadius="xl"
                px={4}
                py={3}
                borderWidth="1px"
                borderColor="red.500"
                boxShadow="0 0 20px rgba(239, 68, 68, 0.15)"
              >
                <Text fontSize="sm" color="red.100" fontWeight="medium">
                  {error}
                </Text>
              </Box>
            </MotionBox>
          ) : null}
        </AnimatePresence>

        <HStack>
          <Button
            data-testid="submit-job"
            type="submit"
            size="lg"
            isLoading={loading}
            isDisabled={disabled}
            px={8}
            _hover={{ transform: "translateY(-1px)", boxShadow: "0 8px 24px rgba(6, 182, 212, 0.35)" }}
            transition="all 0.2s ease"
          >
            Submit job
          </Button>
        </HStack>
      </VStack>
    </MotionBox>
  );
}
