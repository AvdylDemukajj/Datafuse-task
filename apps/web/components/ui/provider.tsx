"use client";

import { ChakraProvider, extendTheme, type ThemeConfig } from "@chakra-ui/react";

const config: ThemeConfig = {
  initialColorMode: "dark",
  useSystemColorMode: false,
};

const theme = extendTheme({
  config,
  colors: {
    brand: {
      50: "#ecfeff",
      100: "#cffafe",
      200: "#a5f3fc",
      300: "#67e8f9",
      400: "#22d3ee",
      500: "#06b6d4",
      600: "#0891b2",
      700: "#0e7490",
      800: "#155e75",
      900: "#164e63",
    },
    surface: {
      900: "#0b1220",
      800: "#111b2e",
      700: "#1a2744",
    },
  },
  fonts: {
    heading: "var(--font-inter), system-ui, sans-serif",
    body: "var(--font-inter), system-ui, sans-serif",
  },
  styles: {
    global: {
      body: {
        bg: "surface.900",
        color: "gray.100",
        minHeight: "100vh",
        backgroundImage: `
          radial-gradient(ellipse 100% 80% at 50% -30%, rgba(6, 182, 212, 0.18), transparent 55%),
          radial-gradient(ellipse 70% 50% at 100% 0%, rgba(139, 92, 246, 0.14), transparent 50%),
          radial-gradient(ellipse 60% 40% at 0% 80%, rgba(6, 182, 212, 0.08), transparent 45%),
          linear-gradient(180deg, #0b1220 0%, #0f172a 40%, #0b1220 100%)
        `,
        backgroundAttachment: "fixed",
      },
    },
  },
  components: {
    Button: {
      defaultProps: { colorScheme: "cyan", size: "md" },
      baseStyle: { fontWeight: "semibold", borderRadius: "xl" },
    },
    Input: {
      variants: {
        filled: {
          field: {
            bg: "whiteAlpha.100",
            borderWidth: "1px",
            borderColor: "whiteAlpha.200",
            _hover: { bg: "whiteAlpha.150" },
            _focus: { borderColor: "cyan.400", boxShadow: "0 0 0 1px var(--chakra-colors-cyan-400)" },
          },
        },
      },
      defaultProps: { variant: "filled" },
    },
    Select: {
      variants: {
        filled: {
          field: {
            bg: "whiteAlpha.100",
            borderWidth: "1px",
            borderColor: "whiteAlpha.200",
          },
        },
      },
      defaultProps: { variant: "filled" },
    },
  },
});

export function Provider({ children }: { children: React.ReactNode }) {
  return <ChakraProvider theme={theme}>{children}</ChakraProvider>;
}
