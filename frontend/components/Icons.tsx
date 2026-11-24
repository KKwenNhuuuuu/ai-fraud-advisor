import React from "react";
import Svg, { Path } from "react-native-svg";

export interface IconProps {
  size?: number;
  color?: string;
}

export const AlertIcon: React.FC<IconProps> = ({ size = 24, color = "currentColor" }) => (
  <Svg width={size} height={size} viewBox="0 0 27 27" fill="none">
    <Path
      d="M13.5 3.375L24.75 23.625H2.25L13.5 3.375Z"
      stroke={color}
      strokeWidth={1.8}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
    <Path
      d="M13.5 10.125V15.75M13.5 19.125H13.5113"
      stroke={color}
      strokeWidth={1.8}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </Svg>
);

export const CrossIcon: React.FC<IconProps> = ({ size = 18, color = "currentColor" }) => (
  <Svg width={size} height={size} viewBox="0 0 17 17" fill="none">
    <Path
      d="M4.95831 4.95833L12.0416 12.0417M4.95831 12.0417L12.0416 4.95833"
      stroke={color}
      strokeWidth={1.8}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </Svg>
);

export const CheckIcon: React.FC<IconProps> = ({ size = 18, color = "currentColor" }) => (
  <Svg width={size} height={size} viewBox="0 0 17 17" fill="none">
    <Path
      d="M3.54175 8.5L6.37508 11.3333L13.4584 4.25"
      stroke={color}
      strokeWidth={2}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </Svg>
);

export const BackIcon: React.FC<IconProps> = ({ size = 20, color = "#F8FAFC" }) => (
  <Svg width={size} height={size} viewBox="0 0 20 20" fill="none">
    <Path
      d="M11.6667 5L6.66669 10L11.6667 15"
      stroke={color}
      strokeWidth={2}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </Svg>
);

export const ShieldAlertIcon: React.FC<IconProps> = ({ size = 22, color = "currentColor" }) => (
  <Svg width={size} height={size} viewBox="0 0 22 22" fill="none">
    <Path
      d="M11 2.75L3.66669 5.5V11C3.66669 15.5833 11 19.25 11 19.25C11 19.25 18.3334 15.5833 18.3334 11V5.5L11 2.75Z"
      stroke={color}
      strokeWidth={1.7}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
    <Path
      d="M11 7.33333V11.9167M11 14.6667H11.0092"
      stroke={color}
      strokeWidth={1.7}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </Svg>
);

export const ShieldCheckIcon: React.FC<IconProps> = ({ size = 24, color = "currentColor" }) => (
  <Svg width={size} height={size} viewBox="0 0 24 24" fill="none">
    <Path
      d="M12 3L4 6V12C4 17 12 21 12 21C12 21 20 17 20 12V6L12 3Z"
      stroke={color}
      strokeWidth={1.8}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
    <Path
      d="M8 12L11 15L16 9"
      stroke={color}
      strokeWidth={1.8}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </Svg>
);

export const LinkIcon: React.FC<IconProps> = ({ size = 18, color = "#FDE68A" }) => (
  <Svg width={size} height={size} viewBox="0 0 18 18" fill="none">
    <Path
      d="M8.25 9.525L10.95 6.825M6.9 11.55L6.225 12.225C5.688 12.762 4.96 13.064 4.2 13.064C3.44 13.064 2.712 12.762 2.175 12.225C1.638 11.688 1.336 10.96 1.336 10.2C1.336 9.44 1.638 8.712 2.175 8.175L5.55 4.8C5.803 4.513 6.115 4.283 6.464 4.125C6.813 3.967 7.192 3.886 7.575 3.886C7.958 3.886 8.337 3.967 8.686 4.125C9.035 4.283 9.347 4.513 9.6 4.8M9.6 6.15L10.275 5.475C10.812 4.938 11.54 4.636 12.3 4.636C12.676 4.636 13.049 4.71 13.396 4.854C13.743 4.998 14.059 5.209 14.325 5.475C14.591 5.741 14.802 6.057 14.946 6.404C15.09 6.752 15.164 7.124 15.164 7.5C15.164 7.876 15.09 8.248 14.946 8.596C14.802 8.943 14.591 9.259 14.325 9.525L10.95 12.9C10.697 13.187 10.385 13.417 10.036 13.575C9.687 13.733 9.308 13.814 8.925 13.814C8.542 13.814 8.163 13.733 7.814 13.575C7.465 13.417 7.153 13.187 6.9 12.9"
      stroke={color}
      strokeWidth={1.5}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </Svg>
);

export const BoltIcon: React.FC<IconProps> = ({ size = 14, color = "#FDE68A" }) => (
  <Svg width={size} height={size} viewBox="0 0 14 14" fill="none">
    <Path
      d="M7.58334 1.16667L2.33334 8.16667H6.41667L5.83334 12.8333L11.6667 5.83333H7.58334L8.16667 1.16667H7.58334Z"
      stroke={color}
      strokeWidth={1.5}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </Svg>
);

export const ClipboardIcon: React.FC<IconProps> = ({ size = 15, color = "#22D3EE" }) => (
  <Svg width={size} height={size} viewBox="0 0 15 15" fill="none">
    <Path
      d="M5 3.125H10.625C11.3154 3.125 11.875 3.68464 11.875 4.375V11.875C11.875 12.5654 11.3154 13.125 10.625 13.125H5C4.30964 13.125 3.75 12.5654 3.75 11.875V4.375C3.75 3.68464 4.30964 3.125 5 3.125Z"
      stroke={color}
      strokeWidth={1.4}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
    <Path
      d="M5.625 3.125V1.875H10V4.375H5.625V3.125Z"
      stroke={color}
      strokeWidth={1.4}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </Svg>
);

export const QrIcon: React.FC<IconProps> = ({ size = 24, color = "#22D3EE" }) => (
  <Svg width={size} height={size} viewBox="0 0 24 24" fill="none">
    <Path
      d="M21 12H15M12 3V6M3 12H9M12 9V18M9 3H3V9H9V3ZM21 3H15V9H21V3ZM9 15H3V21H9V15ZM15 15H18V18H21V21H15V15Z"
      stroke={color}
      strokeWidth={1.8}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </Svg>
);

export const ImageIcon: React.FC<IconProps> = ({ size = 24, color = "#22D3EE" }) => (
  <Svg width={size} height={size} viewBox="0 0 24 24" fill="none">
    <Path
      d="M6 3H18C19.6569 3 21 4.34315 21 6V18C21 19.6569 19.6569 21 18 21H6C4.34315 21 3 19.6569 3 18V6C3 4.34315 4.34315 3 6 3Z"
      stroke={color}
      strokeWidth={1.8}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
    <Path
      d="M9 8C9 8.55228 8.55228 9 8 9C7.44772 9 7 8.55228 7 8C7 7.44772 7.44772 7 8 7C8.55228 7 9 7.44772 9 8Z"
      stroke={color}
      strokeWidth={1.8}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
    <Path
      d="M3 17L8 12L12 16L16 10L21 17"
      stroke={color}
      strokeWidth={1.8}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </Svg>
);

export const LockIcon: React.FC<IconProps> = ({ size = 15, color = "#94A3B8" }) => (
  <Svg width={size} height={size} viewBox="0 0 15 15" fill="none">
    <Path
      d="M4.375 6.25H10.625C11.3154 6.25 11.875 6.80964 11.875 7.5V11.875C11.875 12.5654 11.3154 13.125 10.625 13.125H4.375C3.68464 13.125 3.125 12.5654 3.125 11.875V7.5C3.125 6.80964 3.68464 6.25 4.375 6.25Z"
      stroke={color}
      strokeWidth={1.4}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
    <Path
      d="M5 6.25V4.375C5 3.71196 5.26339 3.07607 5.73223 2.60723C6.20107 2.13839 6.83696 1.875 7.5 1.875C8.16304 1.875 8.79893 2.13839 9.26777 2.60723C9.73661 3.07607 10 3.71196 10 4.375V6.25M7.5 9.375V10.625"
      stroke={color}
      strokeWidth={1.4}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </Svg>
);

