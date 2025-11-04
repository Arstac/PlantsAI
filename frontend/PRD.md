# Plant Health Diagnostic Web App - Frontend

A sophisticated plant health monitoring application that empowers users to diagnose and track their plants' wellbeing through AI-powered analysis of images and descriptions.

**Experience Qualities**:
1. **Trustworthy** - Medical-grade interface that inspires confidence in diagnostic results with clear data presentation and transparent confidence scoring
2. **Nurturing** - Warm, botanical aesthetic that feels caring and supportive, making plant care feel accessible rather than intimidating
3. **Efficient** - Streamlined workflows from capture to diagnosis, respecting users' time while maintaining thoroughness

**Complexity Level**: Light Application (multiple features with basic state)
- The frontend manages plant records, diagnostic submissions, and result viewing with persistent state, but doesn't handle complex user accounts or advanced data relationships—those are handled by the backend API.

## Essential Features

### Plant Registration
- **Functionality**: Create and store plant profiles with name, species, notes, and optional photo
- **Purpose**: Establishes a historical record for tracking plant health over time
- **Trigger**: User clicks "Add Plant" button from dashboard
- **Progression**: Dashboard → Add Plant Modal → Enter details + optional photo → Save → Plant Card appears in dashboard
- **Success criteria**: Plant appears in dashboard with all entered information, photo displays if uploaded

### Image Upload & Observation
- **Functionality**: Upload up to 3 images with accompanying text description of plant condition
- **Purpose**: Provides multimodal input for AI diagnosis (visual + contextual information)
- **Trigger**: User selects a plant and clicks "New Diagnosis"
- **Progression**: Plant view → New Diagnosis Modal → Upload 1-3 images → Add text description → Submit → Loading state → Results
- **Success criteria**: Images preview correctly, submission triggers backend processing, loading state shows progress

### AI Diagnosis Display
- **Functionality**: Present structured diagnostic results in an organized, scannable format
- **Purpose**: Deliver actionable insights about plant health in a format that's easy to understand and act upon
- **Trigger**: Diagnostic processing completes (polling detects completion)
- **Progression**: Loading state → Result notification → Tabbed diagnostic view (Overview/Causes/Treatment/Confidence/Observation)
- **Success criteria**: All diagnostic fields render correctly, tabs navigate smoothly, confidence level is visually represented

### Historical Timeline
- **Functionality**: Display chronological history of all diagnostics for a specific plant
- **Purpose**: Track plant health trends over time and reference past treatments
- **Trigger**: User clicks "History" button on plant card
- **Progression**: Plant card → History view → Timeline with diagnostic cards → Click card to view full details
- **Success criteria**: Diagnostics display in reverse chronological order, each card shows summary and timestamp

## Edge Case Handling

- **No plants yet**: Empty state with large "Add Your First Plant" call-to-action and brief onboarding message
- **Failed image upload**: Toast notification with retry option, prevents diagnostic submission until images are valid
- **Diagnostic processing timeout**: After 60 seconds of polling, show "Taking longer than expected" message with manual refresh option
- **Low confidence diagnosis**: Visual indicator (amber/yellow) when confidence < 0.5, with disclaimer text about seeking expert opinion
- **Offline mode**: Detect network loss, show banner, queue actions for retry when connection restored
- **No images uploaded**: Require at least 1 image before enabling "Diagnose" button, show helper text
- **API errors**: Graceful error messages that explain what went wrong without technical jargon

## Design Direction

The design should feel like a premium healthcare app but for plants—clinical precision meets botanical warmth. Think Apple Health meets a botanical garden. The interface should be calming and trustworthy, with generous whitespace and nature-inspired colors. The experience should feel more like consulting a plant doctor than using a tech tool, with clear visual hierarchy that guides users through diagnostics without overwhelming them.

## Color Selection

Analogous (adjacent colors on color wheel) - Using a nature-inspired palette centered on botanical greens with earth tones, creating a calming, organic atmosphere that feels grounded and trustworthy.

- **Primary Color**: Deep Forest Green `oklch(0.45 0.09 155)` - Represents plant vitality and growth, used for primary actions and navigation
- **Secondary Colors**: Sage Green `oklch(0.65 0.06 145)` for secondary actions and muted backgrounds; Warm Terracotta `oklch(0.62 0.11 45)` for alerts and important status indicators
- **Accent Color**: Fresh Leaf Green `oklch(0.72 0.15 148)` - Energetic highlight for interactive elements, CTAs, and success states
- **Foreground/Background Pairings**:
  - Background (Soft Cream `oklch(0.97 0.01 85)`): Charcoal text `oklch(0.25 0.01 155)` - Ratio 11.2:1 ✓
  - Card (White `oklch(0.99 0 0)`): Charcoal text `oklch(0.25 0.01 155)` - Ratio 12.8:1 ✓
  - Primary (Deep Forest `oklch(0.45 0.09 155)`): White text `oklch(0.99 0 0)` - Ratio 6.8:1 ✓
  - Secondary (Sage `oklch(0.65 0.06 145)`): Charcoal text `oklch(0.25 0.01 155)` - Ratio 4.7:1 ✓
  - Accent (Fresh Leaf `oklch(0.72 0.15 148)`): Charcoal text `oklch(0.25 0.01 155)` - Ratio 5.2:1 ✓
  - Muted (Light Sage `oklch(0.92 0.02 145)`): Medium Gray text `oklch(0.5 0.01 155)` - Ratio 4.9:1 ✓

## Font Selection

Typography should balance scientific credibility with approachability—clean sans-serif that feels modern and trustworthy without being cold. Using Inter for its excellent legibility at all sizes and humanist warmth.

- **Typographic Hierarchy**:
  - H1 (App Title): Inter Bold / 32px / -0.02em tracking / 1.2 line-height
  - H2 (Section Headers): Inter SemiBold / 24px / -0.01em tracking / 1.3 line-height
  - H3 (Card Titles): Inter Medium / 18px / normal tracking / 1.4 line-height
  - Body (Main Text): Inter Regular / 15px / normal tracking / 1.6 line-height
  - Small (Metadata): Inter Regular / 13px / 0.01em tracking / 1.5 line-height
  - Label (Form Labels): Inter Medium / 14px / normal tracking / 1.4 line-height

## Animations

Subtle, purposeful motion that feels organic and natural—nothing jarring or mechanical. Animations should mimic gentle plant movements (slight swaying, gradual growth) rather than sharp digital transitions.

- **Purposeful Meaning**: Ease-in-out curves that feel botanical—smooth acceleration like a leaf unfurling, gentle deceleration like a branch settling
- **Hierarchy of Movement**: Primary actions (diagnosis submission) get confident, noticeable animation; secondary interactions (tab switching) get subtle fades; micro-interactions (hover states) get minimal scale/color shifts

## Component Selection

- **Components**: 
  - Dialog (for Add Plant and New Diagnosis modals) with overlay backdrop
  - Card (for plant tiles and diagnostic history items) with hover elevation
  - Tabs (for diagnostic result views) with animated indicator
  - Button (with clear primary/secondary/ghost variants)
  - Input, Textarea, Label (for forms)
  - Progress (for confidence level visualization)
  - Badge (for status indicators: pending/completed/needs_review)
  - ScrollArea (for timeline history)
  - Separator (for content section divisions)
  - Avatar (for plant thumbnail display)
  - Alert (for low confidence warnings)

- **Customizations**: 
  - Custom image upload component with drag-drop, preview thumbnails, and remove functionality
  - Custom diagnostic result card with expandable sections
  - Custom timeline component with connecting lines between diagnostic cards
  - Loading skeleton specific to diagnostic result structure

- **States**: 
  - Buttons: Default with subtle shadow, hover with slight lift and color shift, active with press down effect, disabled with reduced opacity and no hover
  - Inputs: Default with light border, focus with accent ring and darker border, error with destructive color and shake animation, success with accent border
  - Cards: Default flat, hover with subtle shadow and 2px lift, selected with accent border

- **Icon Selection**: 
  - Leaf (plant/nature), Plus (add), Camera (photo upload), Activity (diagnosis), Clock (history), AlertTriangle (warnings), CheckCircle (success), XCircle (errors), ChevronRight (navigation), Info (information)

- **Spacing**: 
  - Container padding: 6 (24px)
  - Section gaps: 8 (32px)
  - Card internal padding: 6 (24px)
  - Form field spacing: 4 (16px)
  - Button padding: 4 horizontal, 2.5 vertical (16px × 10px)

- **Mobile**: 
  - Stack all content vertically below 768px
  - Single column plant grid on mobile, 2 columns on tablet, 3+ on desktop
  - Bottom sheet modals instead of centered dialogs on mobile
  - Larger touch targets (min 44px) for mobile buttons and cards
  - Fixed bottom action bar for primary CTAs on mobile forms
  - Collapsible sections in diagnostic results for better mobile scanning
