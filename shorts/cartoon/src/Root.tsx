import React from "react";
import { Composition } from "remotion";
import { BridgeShort, BRIDGE_FRAMES } from "./videos/bridge/Bridge";
import { WobblyShort, WOBBLY_FRAMES } from "./videos/wobbly/Wobbly";

export const Root: React.FC = () => (
  <>
    <Composition id="BridgeShort" component={BridgeShort} durationInFrames={BRIDGE_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="WobblyShort" component={WobblyShort} durationInFrames={WOBBLY_FRAMES} fps={30} width={1080} height={1920} />
  </>
);
