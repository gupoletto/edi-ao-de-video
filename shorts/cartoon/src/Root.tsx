import React from "react";
import { Composition } from "remotion";
import { BridgeShort, BRIDGE_FRAMES } from "./videos/bridge/Bridge";
import { WobblyShort, WOBBLY_FRAMES } from "./videos/wobbly/Wobbly";
import { GeloShort, GELO_FRAMES } from "./videos/gelo/Gelo";
import { OnibusShort, ONIBUS_FRAMES } from "./videos/onibus/Onibus";

export const Root: React.FC = () => (
  <>
    <Composition id="BridgeShort" component={BridgeShort} durationInFrames={BRIDGE_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="OnibusShort" component={OnibusShort} durationInFrames={ONIBUS_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="WobblyShort" component={WobblyShort} durationInFrames={WOBBLY_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="GeloShort" component={GeloShort} durationInFrames={GELO_FRAMES} fps={30} width={1080} height={1920} />
  </>
);
