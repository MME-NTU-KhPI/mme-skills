# Reasoned decisions: a reason for every choice

## Why this matters

A mentor wants every decision reasoned: why this architecture, why this activation function, why average pooling, why this strategy. A choice with no reason reads as an accident, and a reader cannot judge whether the result depends on it. The model papers give the reason in one sentence next to the choice, and the reason is a fact: a property of the problem, a number, a reference or an earlier result. Examples below use the keys of `common.md`; each quote is checked against its PDF. On 2026-11-06, on a draft, the mentor wrote "What for? What is this?" next to a displayed equation and asked, of the potential energy, to "write where it comes from and why (completeness of the presentation)" (`mentor-comments.md`, M3, M13). The demand is the same for an equation, a convention and a baseline as for a choice: where it comes from, and why the reader needs it.

## The forms of a reason in the model papers

1. **A bounded effect, from a reference.** The neglected effect is small, with its number and its source: "since according to the results obtained in [25], the effect of flexural rigidity on the vibration frequencies does not exceed 0.53%" (VIB p. 4).
2. **A property of the problem that fixes the choice, with the gain.** "Since the stress tensor is symmetric, using a specialized solver instead of general-purpose methods for finding eigenvalues reduces computation time by 30–40%" (P9 p. 6). The sentence names the property, the choice, the alternative and the measured gain.
3. **An observation in the data that rules out an alternative.** "This deviation from normality ... justifies the use of a non-parametric kernel density estimation approach instead of classical parametric fits." (LNCS p. 6).
4. **A criterion that the chosen value meets.** "The analysis window was selected to be sufficiently long (30 s at a 4 kHz sampling rate) for both modes to decay below 0.1%" (VIB p. 12).
5. **A condition that sets a parameter.** "Its value is chosen in such a way that the frequency of the first harmonic corresponds to the given one." (VIB p. 5)
6. **A consequence of the geometry or of an earlier analysis.** "a square packing arrangement is characterized by four nearest neighbors. Therefore, the primary analysis was performed for k=4." (P37 p. 8)
7. **A constraint that excludes an option.** "due to the impossibility of concatenating these loads into large feature maps without a significant increase in the calculation time" (HAIT p. 5).
8. **A scoped simplification.** Say what the simplification is not: "is an engineering simplification rather than a claim that string damping is intrinsically linear in frequency" (VIB p. 16).
9. **A method from its theory.** "The form of expression (4) is selected based on the method of eigenmode decomposition." (VIB p. 5)

## The weak forms that the mentor asks about

- **A choice with no reason**: "For the loss function, the root-mean-square error (RMSE) is selected for all points of the original matrix" (HAIT p. 6). Why the RMSE, and not a relative norm or the error of the stress that the paper cares about?
- **A purpose with no evidence**: "To increase the speed and stability of training, the type of part of the convolutional layers has been changed." (HAIT p. 1). Which measurement showed the gain, and how large was it?

## How to write the reason

Put it in the sentence that introduces the choice, or in the next one:

> <The choice> is used [in <block>], because <a property of the problem, a measurement, or a reference>. <The usual alternative> is not used, because <its reason>.

- A reason is a fact that the paper or a cited source holds. A purpose ("to increase stability") is a reason only together with the evidence that it works.
- Name the alternative when a reader would expect it (max pooling against average pooling, ReLU against a smooth activation, a parametric fit against a kernel estimate).
- Keep the reason to one or two sentences. A long comparison (an ablation) goes to the results, and the methods point to it: "the effect of the receptive field is studied in Section 5.2".
- A value fixed in the study gets its source: a reference, a pilot run, a convergence check or a rule stated in the methods.

## The same demand for equations, conventions and baselines

- An equation: the sentence before it says what it is and why it is needed; the derivation says where it comes from (`chapters/methods.md`, section 4; M3, M13).
- A constant that the authors chose (a loss weight, a threshold): its origin stands in the same sentence as its value, the rule that produced it and the run or source it came from, or a citation; the mentor marked a bare weight "Magic number?" and asked for a reference (M36).
- A convention or a scope statement ("errors are measured against the discrete solution"): the sentence after it says what follows for the reader, with the number (the discretization error of the ground truth; M15).
- A reference model or baseline: its own sentence at its first mention says what it is and why the comparison is fair (M10).

## The reason and the component table (M48, M50, 2026-11-28)

The methods present the final model, so the reason of a component stands there in one clause. Its strongest form is a measured comparison: the row of the component table in the Results, which gives the metric of the alternative that the study tried ("the alternative had a higher error, Table N"). A reason does not need a paragraph. A standard value that a reader accepts without a question (a common setting in the settings table) needs no sentence. A value that the authors chose still carries its origin (M36). Do not explain what a table or a figure already makes clear (M48).

## Never invent a reason

When the source of the draft gives no reason, do not make one up. A plausible but untrue reason is worse than a missing one, because the mentor will ask about it and the authors cannot defend it. In the revise and draft modes, write the choice and mark the place `[reason: why <choice>?]`; in the review mode, list it as a question for the author. Look for the reason first in the study records, the decision record and the work log of the project, which the paper brief names.

## Choices that a paper on machine learning and the finite element method must justify

For each row, the paper states the choice and one reason of the kinds above. The third column says what kind of reason usually fits; it is not a reason by itself.

| area | the choice | the kind of reason that fits |
|---|---|---|
| data | which program made the microstructures and how (Voronoi, cellular automata), their number and the split into training, validation and test | what the generator reproduces (grain shape, statistics); how many samples the error needs to stabilize; why the test set is independent |
| data | resolution (voxels per cell), material constants, the anisotropy range | a convergence check; the source of the constants; which materials span the range of interest |
| data | loads and boundary conditions (unit loads, periodic cell) | linearity, which lets unit loads span all loads; periodicity of the representative cell |
| solver | the solver of the ground truth, its element and its tolerance; what any other program (ANSYS) produced or only checked | a check against the other program with its count and result; the error that the tolerance leaves against the error of the model; the discretization error of the ground truth (a grid refinement) against the error of the model (M2, M11, M15) |
| model | the architecture family (U-Net, FNO, plain CNN, a learned iteration) | which property of the problem it matches (multi-scale fields, periodicity, a solver step); a comparison in the results |
| model | depth, width and receptive field | the size of the cell and of the grains; a measured trend of the error |
| model | the activation function | smoothness, gradient flow, or a measured comparison with the usual alternative (ReLU) |
| model | pooling and downsampling (average, max, strided convolution, none) | what the operation keeps of a field (the mean or the peak); a measured comparison |
| model | normalization, padding, skip connections, the output (displacement or stress) | stable training at the batch size used; circular padding for a periodic cell; equilibrium or compatibility that the output keeps by construction |
| physics | the loss terms (ground truth, energy, equilibrium), their weights (fixed or adaptive), the treatment of symmetry | which physical law each term imposes; how the weight was set (a reference rule, a pilot run); augmentation against an equivariant layer |
| training | the optimizer, the learning rate and its schedule, the batch size, the number of steps, early stopping, the initialization | a reference or a pilot run; the memory limit; the validation curve that shows where training stops improving |
| training | the number of repeated trainings (seeds) | the spread that the comparison must resolve |
| evaluation | the metric, the reference models and baselines, the test sets; which materials and data sets are reported | what the metric measures that matters for the use (the stress error, not only the loss); a baseline that a reader expects; data that training never saw; every trained one, or the reason for leaving one out (M4) |
| implementation | the framework, the precision (float32 or float64), the hardware of the timings | the precision that the error needs; the same hardware for every timed method |
