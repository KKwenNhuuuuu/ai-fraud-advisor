declare module "react-native-safe-area-context" {
  import * as React from "react";
  import { ViewProps } from "react-native";

  export interface EdgeInsets {
    top: number;
    right: number;
    bottom: number;
    left: number;
  }

  export interface SafeAreaViewProps extends ViewProps {
    edges?: ReadonlyArray<"top" | "right" | "bottom" | "left">;
    children?: React.ReactNode;
  }

  export const SafeAreaProvider: React.FC<{ children?: React.ReactNode }>;
  export const SafeAreaView: React.FC<SafeAreaViewProps>;
  export const useSafeAreaInsets: () => EdgeInsets;
}

declare module "expo-status-bar" {
  import * as React from "react";
  export interface StatusBarProps {
    style?: "auto" | "inverted" | "light" | "dark";
    animated?: boolean;
    hidden?: boolean;
    backgroundColor?: string;
    translucent?: boolean;
  }
  export const StatusBar: React.FC<StatusBarProps>;
}

declare module "expo-clipboard" {
  export function getStringAsync(): Promise<string>;
  export function setStringAsync(text: string): Promise<boolean>;
  export function hasStringAsync(): Promise<boolean>;
}

declare module "expo-image-picker" {
  export enum MediaTypeOptions {
    All = "All",
    Videos = "Videos",
    Images = "Images",
  }

  export interface ImagePickerAsset {
    uri: string;
    width: number;
    height: number;
    base64?: string | null;
    fileName?: string | null;
    fileSize?: number;
    type?: "image" | "video";
  }

  export interface ImagePickerResult {
    canceled: boolean;
    assets: ImagePickerAsset[] | null;
  }

  export interface ImagePickerOptions {
    mediaTypes?: MediaTypeOptions;
    allowsEditing?: boolean;
    quality?: number;
    base64?: boolean;
    aspect?: [number, number];
  }

  export interface PermissionResponse {
    status: "granted" | "undetermined" | "denied";
    granted: boolean;
    canAskAgain: boolean;
    expires: "never" | number;
  }

  export function requestMediaLibraryPermissionsAsync(): Promise<PermissionResponse>;
  export function requestCameraPermissionsAsync(): Promise<PermissionResponse>;
  export function launchImageLibraryAsync(options?: ImagePickerOptions): Promise<ImagePickerResult>;
  export function launchCameraAsync(options?: ImagePickerOptions): Promise<ImagePickerResult>;
}

declare module "react-native-svg" {
  import * as React from "react";
  import { ViewProps } from "react-native";

  export interface SvgProps extends ViewProps {
    width?: number | string;
    height?: number | string;
    viewBox?: string;
    fill?: string;
    color?: string;
  }

  export interface PathProps {
    d?: string;
    fill?: string;
    stroke?: string;
    strokeWidth?: number | string;
    strokeLinecap?: "butt" | "round" | "square";
    strokeLinejoin?: "miter" | "round" | "bevel";
  }

  const Svg: React.FC<SvgProps>;
  export const Path: React.FC<PathProps>;
  export const G: React.FC<ViewProps>;
  export const Rect: React.FC<any>;
  export const Circle: React.FC<any>;
  export default Svg;
}

