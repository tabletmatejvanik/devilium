// Copyright 2021 The Chromium Authors
// Use of this source code is governed by a BSD-style license that can be
// found in the LICENSE file.

#include "chrome/browser/ui/color/chrome_color_mixers.h"

#include <memory>
#include <string_view>

#include "base/functional/bind.h"
#include "base/no_destructor.h"
#include "chrome/browser/ui/color/chrome_color_id.h"
#include "chrome/browser/ui/color/chrome_color_mixer.h"
#include "ui/color/color_id.h"
#include "ui/color/color_mixer.h"
#include "ui/color/color_provider.h"
#include "ui/color/color_recipe.h"
#include "ui/color/color_transform.h"
#include "chrome/browser/ui/color/chrome_color_provider_utils.h"
#include "chrome/browser/ui/color/material_chrome_color_mixer.h"
#include "chrome/browser/ui/color/material_new_tab_page_color_mixer.h"
#include "chrome/browser/ui/color/material_omnibox_color_mixer.h"
#include "chrome/browser/ui/color/material_side_panel_color_mixer.h"
#include "chrome/browser/ui/color/material_tab_strip_color_mixer.h"
#include "chrome/browser/ui/color/native_chrome_color_mixer.h"
#include "chrome/browser/ui/color/new_tab_page_color_mixer.h"
#include "chrome/browser/ui/color/omnibox_color_mixer.h"
#include "chrome/browser/ui/color/product_specifications_color_mixer.h"
#include "chrome/browser/ui/color/tab_strip_color_mixer.h"
#include "ui/color/color_provider_utils.h"

namespace {

class ChromeColorProviderUtilsCallbacks
    : public ui::ColorProviderUtilsCallbacks {
 public:
  bool ColorIdToCSSColorId(ui::ColorId color_id,
                           std::string_view* css_name) override;
};

bool ChromeColorProviderUtilsCallbacks::ColorIdToCSSColorId(
    ui::ColorId color_id,
    std::string_view* css_name) {
  std::string_view name = ChromeColorIdToCSSColorId(color_id);
  if (!name.empty()) {
    *css_name = name;
    return true;
  }
  return false;
}

}  // namespace

void AddChromeColorMixers(ui::ColorProvider* provider,
                          const ui::ColorProviderKey& key) {
  static base::NoDestructor<ChromeColorProviderUtilsCallbacks>
      chrome_color_provider_utils_callbacks;
  ui::SetColorProviderUtilsCallbacks(
      chrome_color_provider_utils_callbacks.get());
  AddChromeColorMixer(provider, key);
  AddNewTabPageColorMixer(provider, key);
  AddOmniboxColorMixer(provider, key);
  AddProductSpecificationsColorMixer(provider, key);
  AddTabStripColorMixer(provider, key);

  MaybeAddMaterialChromeColorMixer(provider, key);
  AddMaterialNewTabPageColorMixer(provider, key);
  EmptyColorMixer(provider, key);
  EmptyColorMixer(provider, key);
  EmptyColorMixer(provider, key);

  // Must be the last one in order to override other mixer colors.
  AddNativeChromeColorMixer(provider, key);

  if (key.custom_theme) {
    key.custom_theme->AddColorMixers(provider, key);
  }

  if (key.app_controller) {
    key.app_controller->AddColorMixers(provider, key);
  }

  // === DEVILIUM FINAL GLOBAL MIXER (runs LAST — nothing can override this) ===
  {
    ui::ColorMixer& d = provider->AddMixer();
    constexpr SkColor kBlk = SkColorSetRGB(0x00, 0x00, 0x00);
    constexpr SkColor kGlass = SkColorSetRGB(0x0C, 0x00, 0x00);
    constexpr SkColor kHover = SkColorSetRGB(0x26, 0x00, 0x00);
    constexpr SkColor kAcc = SkColorSetRGB(0xAF, 0x00, 0x00);
    constexpr SkColor kAccHi = SkColorSetRGB(0xDF, 0x1A, 0x1A);
    constexpr SkColor kTxt = SkColorSetRGB(0xF8, 0xEE, 0xEE);
    constexpr SkColor kMute = SkColorSetRGB(0xC8, 0x9E, 0x9E);

    // Dialogs, bubbles, menus, tooltips, popups (incl. crash restore "Vzkřísit spadlé karty?")
    d[ui::kColorDialogBackground] = {kBlk};
    d[ui::kColorDialogForeground] = {kTxt};
    d[ui::kColorBubbleBackground] = {kBlk};
    d[ui::kColorBubbleBorder] = {kAcc};
    d[ui::kColorBubbleFooterBackground] = {kGlass};
    d[ui::kColorMenuBackground] = {kGlass};
    d[ui::kColorMenuBorder] = {kAcc};
    d[ui::kColorMenuItemBackgroundHighlighted] = {kHover};
    d[ui::kColorMenuItemBackgroundSelected] = {kHover};
    d[ui::kColorMenuItemForeground] = {kTxt};
    d[ui::kColorMenuItemForegroundHighlighted] = {kTxt};
    d[ui::kColorMenuItemForegroundSelected] = {kAccHi};
    d[ui::kColorMenuSeparator] = {kAcc};
    d[ui::kColorTooltipBackground] = {kBlk};
    d[ui::kColorTooltipForeground] = {kTxt};

    // Buttons, fields, focus rings, combos, links
    d[ui::kColorButtonBackground] = {kGlass};
    d[ui::kColorButtonBackgroundPressed] = {kHover};
    d[ui::kColorButtonBackgroundTonal] = {kAcc};
    d[ui::kColorButtonBackgroundProminent] = {kAcc};
    d[ui::kColorButtonBackgroundProminentFocused] = {kAccHi};
    d[ui::kColorButtonBackgroundProminentDisabled] = {kHover};
    d[ui::kColorButtonForeground] = {kTxt};
    d[ui::kColorButtonForegroundTonal] = {SK_ColorWHITE};
    d[ui::kColorButtonForegroundProminent] = {SK_ColorWHITE};
    d[ui::kColorButtonBorder] = {kAcc};
    d[ui::kColorFocusableBorderFocused] = {kAcc};
    d[ui::kColorLinkForeground] = {kAccHi};
    d[ui::kColorLinkForegroundPressed] = {SK_ColorWHITE};
    d[ui::kColorTextfieldBackground] = {kBlk};
    d[ui::kColorTextfieldForeground] = {kTxt};
    d[ui::kColorTextfieldSelectionBackground] = {kAcc};
    d[ui::kColorTextfieldSelectionForeground] = {SK_ColorWHITE};
    d[ui::kColorComboboxBackground] = {kGlass};
    d[ui::kColorThrobber] = {kAcc};

    // Material 3 / Sys tokens (what modern Chrome bubbles & WebUIs actually read!)
    d[ui::kColorSysPrimary] = {kAcc};
    d[ui::kColorSysOnPrimary] = {SK_ColorWHITE};
    d[ui::kColorSysPrimaryContainer] = {kAcc};
    d[ui::kColorSysOnPrimaryContainer] = {SK_ColorWHITE};
    d[ui::kColorSysSecondaryContainer] = {kHover};
    d[ui::kColorSysOnSecondaryContainer] = {kTxt};
    d[ui::kColorSysTonalContainer] = {kAcc};
    d[ui::kColorSysOnTonalContainer] = {SK_ColorWHITE};
    d[ui::kColorSysTonalOutline] = {kAcc};
    d[ui::kColorSysInversePrimary] = {kAccHi};
    d[ui::kColorSysSurface] = {kBlk};
    d[ui::kColorSysSurface1] = {kGlass};
    d[ui::kColorSysSurface2] = {kGlass};
    d[ui::kColorSysSurface3] = {kHover};
    d[ui::kColorSysSurface4] = {kHover};
    d[ui::kColorSysSurface5] = {kHover};
    d[ui::kColorSysSurfaceVariant] = {kGlass};
    d[ui::kColorSysHeader] = {kBlk};
    d[ui::kColorSysHeaderContainer] = {kGlass};
    d[ui::kColorSysOnSurface] = {kTxt};
    d[ui::kColorSysOnSurfaceSubtle] = {kMute};
    d[ui::kColorSysOnSurfaceSecondary] = {kMute};
    d[ui::kColorSysBase] = {kBlk};
    d[ui::kColorSysBaseContainer] = {kGlass};
    d[ui::kColorSysBaseContainerElevated] = {kGlass};
    d[ui::kColorSysOutline] = {kAcc};
    d[ui::kColorSysDivider] = {kAcc};
    d[ui::kColorSysStateHoverOnSubtle] = {SkColorSetA(kAcc, 0x44)};
    d[ui::kColorSysStateHoverOnProminent] = {kAccHi};
    d[ui::kColorSysStateRipplePrimary] = {SkColorSetA(kAcc, 0x55)};

    // Browser chrome: frame, tabs, toolbar, omnibox, downloads, infobar
    d[ui::kColorFrameActive] = {kBlk};
    d[ui::kColorFrameInactive] = {kBlk};
    d[kColorToolbar] = {kBlk};
    d[kColorToolbarButtonIcon] = {kAcc};
    d[kColorToolbarButtonIconHovered] = {kAccHi};
    d[kColorToolbarButtonIconPressed] = {SK_ColorWHITE};
    d[kColorToolbarContentAreaSeparator] = {kAcc};
    d[kColorTabBackgroundActiveFrameActive] = {kGlass};
    d[kColorTabBackgroundActiveFrameInactive] = {kGlass};
    d[kColorTabBackgroundInactiveFrameActive] = {kBlk};
    d[kColorTabBackgroundInactiveFrameInactive] = {kBlk};
    d[kColorTabForegroundActiveFrameActive] = {kTxt};
    d[kColorTabForegroundInactiveFrameActive] = {kMute};
    d[kColorTabDividerFrameActive] = {kAcc};
    d[kColorTabDividerFrameInactive] = {kAcc};
    d[kColorBookmarkBarBackground] = {kBlk};
    d[kColorBookmarkBarForeground] = {kTxt};
    d[kColorBookmarkBarSeparator] = {kAcc};
    d[kColorLocationBarBackground] = {kGlass};
    d[kColorLocationBarBackgroundHovered] = {kHover};
    d[kColorOmniboxText] = {kTxt};
    d[kColorOmniboxResultsBackground] = {kBlk};
    d[kColorOmniboxResultsBackgroundHovered] = {kHover};
    d[kColorOmniboxResultsBackgroundSelected] = {kHover};
    d[kColorOmniboxResultsTextDimmed] = {kMute};
    d[kColorOmniboxResultsUrl] = {kAccHi};
    d[kColorOmniboxResultsUrlSelected] = {kAccHi};
    d[kColorDownloadBubbleInfoBackground] = {kBlk};
    d[kColorInfoBarBackground] = {kGlass};
    d[kColorInfoBarContentAreaSeparator] = {kAcc};
    d[kColorNewTabPageBackground] = {kBlk};
    d[kColorNewTabPageText] = {kTxt};
    d[kColorNewTabPageLink] = {kAccHi};
    d[kColorSidePanelBackground] = {kBlk};
    d[kColorSidePanelHeaderButtonIcon] = {kAcc};
    d[kColorSidePanelContentAreaSeparator] = {kAcc};
  }
}
