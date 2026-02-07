# Responsive Breakpoints Visual Guide

This guide shows how components adapt across different screen sizes.

## Breakpoint System

```
Mobile First Approach:
- Base styles: 0px - 639px (Mobile)
- sm: 640px+ (Large Mobile / Small Tablet)
- md: 768px+ (Tablet)
- lg: 1024px+ (Desktop)
- xl: 1280px+ (Large Desktop)
- 2xl: 1536px+ (Extra Large Desktop)
```

---

## Component Responsive Behavior

### 1. Navbar (components/Navbar.tsx)

**Mobile (375px - 639px)**
```
┌─────────────────────────────────────┐
│ [Todo App]    [🌙][👤]              │ ← h-14 navbar
│                                     │   h-11 w-11 buttons
└─────────────────────────────────────┘
- Logo: text-base (16px)
- Padding: px-4
- Button size: h-11 w-11 (44x44px touch target)
- Spacing: space-x-1, mr-2, mr-3
```

**Desktop (1024px+)**
```
┌─────────────────────────────────────────────────────┐
│ [Todo App]              [🌙] [👤]                    │ ← h-14 navbar
│                                                     │   h-9 w-9 buttons
└─────────────────────────────────────────────────────┘
- Logo: text-lg (18px)
- Padding: px-8
- Button size: h-9 w-9 (36x36px)
- Spacing: space-x-2, mr-4, mr-6
```

---

### 2. Tasks Page Header (app/tasks/page.tsx)

**Mobile (375px - 639px)**
```
┌─────────────────────────────────────┐
│ My Tasks [5]                        │ ← Stack vertically
│ [+ New Task]                        │ ← Full width button
└─────────────────────────────────────┘
- Layout: flex-col (stacked)
- Title: text-2xl
- Badge: text-xs
- Button: w-full h-11 (44px height)
- Padding: py-4 px-3
- Gap: gap-4
```

**Desktop (1024px+)**
```
┌─────────────────────────────────────────────────────┐
│ My Tasks [5]                      [+ New Task]      │ ← Horizontal layout
└─────────────────────────────────────────────────────┘
- Layout: flex-row (horizontal)
- Title: text-3xl
- Badge: text-sm
- Button: w-auto h-10 (40px height)
- Padding: py-8 px-6
- Gap: gap-3
```

---

### 3. Task Filters (components/TaskFilters.tsx)

**Mobile (375px - 639px)**
```
┌─────────────────────────────────────┐
│ [🔍 All Tasks ▼]                   │
│ [↕ Created Date ▼]                 │ ← May wrap to 2 rows
└─────────────────────────────────────┘
- Button height: h-10 (40px)
- Min width: min-w-[120px], min-w-[140px]
- Text: text-sm
- Wrapping: flex-wrap
```

**Desktop (1024px+)**
```
┌─────────────────────────────────────────────────────┐
│ [🔍 All Tasks ▼] [↕ Created Date ▼]                │ ← Single row
└─────────────────────────────────────────────────────┘
- Button height: h-9 (36px)
- Natural width with padding
- Text: text-sm
- No wrapping needed
```

---

### 4. Task Card (components/TaskCard.tsx)

**Mobile (375px - 639px)**
```
┌─────────────────────────────────────┐
│ ☐ Buy groceries         [✏️] [🗑️]  │
│   Get milk, bread, and...           │
└─────────────────────────────────────┘
- Padding: p-3
- Gap: gap-3
- Checkbox: h-5 w-5 (20x20px)
- Title: text-sm
- Description: text-xs, line-clamp-2
- Action buttons: h-11 w-11 (44x44px)
- Text wrapping: break-words
```

**Desktop (1024px+)**
```
┌──────────────────────────────────────────────────────┐
│ ☐ Buy groceries                         [✏️] [🗑️]    │
│   Get milk, bread, and eggs from store               │
└──────────────────────────────────────────────────────┘
- Padding: p-4
- Gap: gap-4
- Checkbox: h-4 w-4 (16x16px)
- Title: text-base
- Description: text-sm, line-clamp-2
- Action buttons: h-8 w-8 (32x32px)
```

---

### 5. Task Form Dialog (components/TaskForm.tsx)

**Mobile (375px - 639px)**
```
┌─────────────────────────────────────┐
│ Create Task                    [×]  │
│ Add a new task to your list.       │
│                                     │
│ Title                               │
│ ┌─────────────────────────────────┐│
│ │ Enter task title                ││ ← h-11 input
│ └─────────────────────────────────┘│
│                                     │
│ Description (Optional)              │
│ ┌─────────────────────────────────┐│
│ │                                 ││
│ │                                 ││ ← min-h-[100px]
│ │                                 ││
│ └─────────────────────────────────┘│
│                                     │
│ [Cancel]                            │ ← Full width
│ [Create Task]                       │ ← Full width
└─────────────────────────────────────┘
- Width: calc(100vw - 2rem) (full width - 32px)
- Max height: max-h-[90vh]
- Scrollable: overflow-y-auto
- Input height: h-11 (44px)
- Button height: h-11 (44px)
- Buttons: Stacked vertically, full width
- Footer: flex-col gap-2
```

**Desktop (1024px+)**
```
┌───────────────────────────────────────────────┐
│ Create Task                              [×]  │
│ Add a new task to your list.                 │
│                                               │
│ Title                                         │
│ ┌───────────────────────────────────────────┐│
│ │ Enter task title                          ││ ← h-10 input
│ └───────────────────────────────────────────┘│
│                                               │
│ Description (Optional)                        │
│ ┌───────────────────────────────────────────┐│
│ │                                           ││
│ │                                           ││
│ │                                           ││
│ └───────────────────────────────────────────┘│
│                                               │
│               [Cancel]  [Create Task]         │ ← Inline
└───────────────────────────────────────────────┘
- Max width: max-w-[500px]
- Normal height: auto
- Input height: h-10 (40px)
- Button height: h-10 (40px)
- Buttons: Inline, auto width
- Footer: flex-row gap-0
```

---

### 6. Auth Pages (app/(auth)/login/page.tsx, signup/page.tsx)

**Mobile (375px - 639px)**
```
┌─────────────────────────────────────┐
│ Login                               │
│ Enter your email and password to    │
│ access your account                 │
│                                     │
│ Email                               │
│ ┌─────────────────────────────────┐│
│ │ john@example.com                ││ ← h-11
│ └─────────────────────────────────┘│
│                                     │
│ Password                            │
│ ┌─────────────────────────────────┐│
│ │ ••••••••                        ││ ← h-11
│ └─────────────────────────────────┘│
│                                     │
│ [Sign In]                           │ ← Full width h-11
│                                     │
│ Don't have an account? Sign up      │
└─────────────────────────────────────┘
- Card width: w-full max-w-md
- Padding: px-4
- Title: text-xl
- Input height: h-11 (44px)
- Button height: h-11 (44px)
- Button width: w-full
```

**Desktop (1024px+)**
```
┌─────────────────────────────────────────────┐
│ Login                                       │
│ Enter your email and password to access     │
│ your account                                │
│                                             │
│ Email                                       │
│ ┌─────────────────────────────────────────┐│
│ │ john@example.com                        ││ ← h-10
│ └─────────────────────────────────────────┘│
│                                             │
│ Password                                    │
│ ┌─────────────────────────────────────────┐│
│ │ ••••••••••••                            ││ ← h-10
│ └─────────────────────────────────────────┘│
│                                             │
│ [Sign In]                                   │ ← Full width h-10
│                                             │
│ Don't have an account? Sign up              │
└─────────────────────────────────────────────┘
- Card width: w-full max-w-md
- Padding: px-6
- Title: text-2xl
- Input height: h-10 (40px)
- Button height: h-10 (40px)
- Button width: w-full (remains full width)
```

---

## Touch Target Guidelines

### Apple iOS Human Interface Guidelines
- **Minimum**: 44x44pt (44x44px at 1x)
- **Recommended**: 48x48pt for frequently used controls

### Google Material Design
- **Minimum**: 48x48dp (48x48px)
- **Recommended**: 48x48dp or larger

### Our Implementation
```
Mobile (< 640px):
- Buttons: 44x44px (h-11 w-11)
- Inputs: 44px height (h-11)
- Checkboxes: 20x20px with adequate padding

Desktop (>= 640px):
- Buttons: 32-40px (h-8 to h-10)
- Inputs: 40px height (h-10)
- Checkboxes: 16x16px
```

---

## Spacing Scale

### Mobile (< 640px)
```
Container padding: px-3 (12px)
Section padding: py-4 (16px)
Element gaps: gap-2 to gap-3 (8-12px)
```

### Tablet (640px - 1023px)
```
Container padding: px-4 (16px)
Section padding: py-6 (24px)
Element gaps: gap-2 to gap-3 (8-12px)
```

### Desktop (>= 1024px)
```
Container padding: px-6 to px-8 (24-32px)
Section padding: py-8 (32px)
Element gaps: gap-3 to gap-4 (12-16px)
```

---

## Typography Scale

### Headings
```
Mobile: text-xl (20px) to text-2xl (24px)
Desktop: text-2xl (24px) to text-3xl (30px)
```

### Body Text
```
Mobile: text-xs (12px) to text-sm (14px)
Desktop: text-sm (14px) to text-base (16px)
```

### Badges and Labels
```
Mobile: text-xs (12px)
Desktop: text-sm (14px)
```

---

## Testing Viewports

### Mobile Devices
```
iPhone SE:        375 x 667px
iPhone 12/13:     390 x 844px
iPhone 14 Pro:    393 x 852px
iPhone 14 Pro Max: 430 x 932px
Samsung Galaxy S21: 360 x 800px
Google Pixel 5:   393 x 851px
```

### Tablets
```
iPad Mini:        768 x 1024px
iPad:             810 x 1080px
iPad Pro 11":     834 x 1194px
iPad Pro 12.9":   1024 x 1366px
```

### Desktop
```
Laptop (small):   1366 x 768px
Desktop (HD):     1920 x 1080px
Desktop (QHD):    2560 x 1440px
Desktop (4K):     3840 x 2160px
```

---

## Common Responsive Patterns Used

### 1. Flex Direction Switch
```tsx
className="flex flex-col sm:flex-row"
// Mobile: Stack vertically
// Desktop: Horizontal row
```

### 2. Width Modifiers
```tsx
className="w-full sm:w-auto"
// Mobile: Full width
// Desktop: Auto width (shrink to content)
```

### 3. Size Scaling
```tsx
className="h-11 sm:h-10"
// Mobile: 44px (touch-friendly)
// Desktop: 40px (compact)
```

### 4. Spacing Progression
```tsx
className="px-3 sm:px-4 lg:px-6"
// Mobile: 12px
// Tablet: 16px
// Desktop: 24px
```

### 5. Text Scaling
```tsx
className="text-sm sm:text-base"
// Mobile: 14px
// Desktop: 16px
```

### 6. Gap Adjustments
```tsx
className="gap-2 sm:gap-3 lg:gap-4"
// Mobile: 8px
// Tablet: 12px
// Desktop: 16px
```

---

## CSS Grid vs Flexbox

### When to use Flexbox (Most of our components)
- One-dimensional layouts (row or column)
- Dynamic content sizing
- Alignment within a single axis
- Wrapping elements

**Examples**: Navbar, TaskCard, TaskFilters, Forms

### When to use Grid (Future enhancements)
- Two-dimensional layouts
- Fixed grid structures
- Complex alignments
- Dashboard layouts

**Potential use**: Task list with multiple columns on large screens

---

## Accessibility + Responsive Considerations

### Focus Indicators
```css
/* Must be visible at all breakpoints */
*:focus-visible {
  @apply ring-2 ring-ring ring-offset-2;
}
```

### Touch Targets
```tsx
// Minimum 44x44px on mobile
className="h-11 w-11 sm:h-9 sm:w-9"
```

### Text Contrast
```
Light mode: Text must be 4.5:1 contrast minimum
Dark mode: Text must be 4.5:1 contrast minimum
Works at all screen sizes
```

### Zoom Support
```
All layouts work up to 200% zoom
Text doesn't overflow or become unreadable
Touch targets remain adequate
```

---

## Performance Considerations

### Mobile Optimizations
- Lazy load images (not yet implemented, but framework ready)
- Minimize animations on lower-end devices
- Use CSS transforms (GPU accelerated) for transitions
- Minimize JavaScript bundle size

### CSS Performance
- Tailwind purges unused styles
- JIT compilation for optimal bundle size
- No runtime CSS-in-JS overhead

### Layout Performance
- Avoid layout thrashing
- Use flexbox/grid for efficient layouts
- Minimize repaints and reflows
- Efficient scrolling (no scroll jank)

---

## Future Enhancements

### Potential Improvements
1. **Adaptive Loading**: Different content strategies for mobile vs desktop
2. **Progressive Enhancement**: Enhanced features for larger screens
3. **Dynamic Imports**: Code-split components not used on mobile
4. **Image Optimization**: Responsive images with srcset
5. **Virtual Scrolling**: For very long task lists
6. **Offline Support**: PWA capabilities for mobile
7. **Gestures**: Swipe to delete on mobile
8. **Breakpoint-specific Features**: Additional filters on desktop only

---

## Summary

Our responsive implementation follows best practices:

✅ **Mobile-first approach**: Base styles for mobile, enhanced for desktop
✅ **Touch-friendly targets**: 44x44px minimum on mobile
✅ **Consistent spacing**: Scales appropriately across breakpoints
✅ **Readable typography**: Size increases with screen size
✅ **Flexible layouts**: Adapt to available space
✅ **Performance-focused**: Efficient CSS and minimal re-renders
✅ **Accessible**: Works with zoom, screen readers, and keyboard

All components are fully responsive from 375px mobile to 4K desktop displays.
