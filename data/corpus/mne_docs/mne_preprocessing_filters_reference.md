# MNE-Python 1.13.2 Preprocessing & Filtering API Reference

Source: Installed `mne` package v1.13.2 docstrings.

## mne.io.BaseRaw.filter

```python
mne.io.BaseRaw.filter(self, l_freq: float | None, h_freq: float | None, picks: str | numpy.ndarray | slice | None = None, filter_length: str | int = 'auto', l_trans_bandwidth: float | str = 'auto', h_trans_bandwidth: float | str = 'auto', n_jobs: int | str | None = None, method: str = 'fir', iir_params: dict | None = None, phase: str = 'zero', fir_window: str = 'hamming', fir_design: str = 'firwin', skip_by_annotation: str | list[str] | tuple[str, ...] = ('edge', 'bad_acq_skip'), pad: str = 'reflect_limited', verbose: bool | str | int | None = None) -> Self
```

Filter a subset of channels/vertices.

Parameters
----------

l_freq : float | None
    For FIR filters, the lower pass-band edge; for IIR filters, the lower
    cutoff frequency. If None the data are only low-passed.

h_freq : float | None
    For FIR filters, the upper pass-band edge; for IIR filters, the upper
    cutoff frequency. If None the data are only high-passed.
picks : str | array-like | slice | None
    Channels to include. Slices and lists of integers will be interpreted as 
    channel indices. In lists, channel *type* strings (e.g., ``['meg', 
    'eeg']``) will pick channels of those types, channel *name* strings (e.g., 
    ``['MEG0111', 'MEG2623']`` will pick the given channels. Can also be the 
    string values ``'all'`` to pick all channels, or ``'data'`` to pick 
    :term:`data channels`. None (default) will pick all data channels. Note 
    that channels in ``info['bads']`` *will be included* if their names or 
    indices are explicitly provided.

filter_length : str | int
    Length of the FIR filter to use (if applicable):

    * **'auto' (default)**: The filter length is chosen based
      on the size of the transition regions (6.6 times the reciprocal
      of the shortest transition band for fir_window='hamming'
      and fir_design="firwin2", and half that for "firwin").
    * **str**: A human-readable time in
      units of "s" or "ms" (e.g., "10s" or "5500ms") will be
      converted to that number of samples if ``phase="zero"``, or
      the shortest power-of-two length at least that duration for
      ``phase="zero-double"``.
    * **int**: Specified length in samples. For fir_design="firwin",
      this should not be used.

l_trans_bandwidth : float | str
    Width of the transition band at the low cut-off frequency in Hz
    (high pass or cutoff 1 in bandpass). Can be "auto"
    (default) to use a multiple of ``l_freq``::

        min(max(l_freq * 0.25, 2), l_freq)

    Only used for ``method='fir'``.

h_trans_bandwidth : float | str
    Width of the transition band at the high cut-off frequency in Hz
    (low pass or cutoff 2 in bandpass). Can be "auto"
    (default in 0.14) to use a multiple of ``h_freq``::

        min(max(h_freq * 0.25, 2.), info['sfreq'] / 2. - h_freq)

    Only used for ``method='fir'``.

n_jobs : int | str
    Number of jobs to run in parallel. Can be ``'cuda'`` if ``cupy``
    is installed properly and ``method='fir'``.

method : str
    ``'fir'`` will use overlap-add FIR filtering, ``'iir'`` will use IIR
    forward-backward filtering (via :func:`~scipy.signal.filtfilt`).

iir_params : dict | None
    Dictionary of parameters to use for IIR filtering.
    If ``iir_params=None`` and ``method="iir"``, 4th order Butterworth will be used.
    For more information, see :func:`mne.filter.construct_iir_filter`.

phase : str
    Phase of the filter.
    When ``method='fir'``, symmetric linear-phase FIR filters are constructed
    with the following behaviors when ``method="fir"``:

    ``"zero"`` (default)
        The delay of this filter is compensated for, making it non-causal.
    ``"minimum"``
        A minimum-phase filter will be constructed by decomposing the zero-phase filter
        into a minimum-phase and all-pass systems, and then retaining only the
        minimum-phase system (of the same length as the original zero-phase filter)
        via :func:`scipy.signal.minimum_phase`.
    ``"zero-double"``
        *This is a legacy option for compatibility with MNE <= 0.13.*
        The filter is applied twice, once forward, and once backward
        (also making it non-causal).
    ``"minimum-half"``
        *This is a legacy option for compatibility with MNE <= 1.6.*
        A minimum-phase filter will be reconstructed from the zero-phase filter with
        half the length of the original filter.

    When ``method='iir'``, ``phase='zero'`` (default) or equivalently ``'zero-double'``
    constructs and applies IIR filter twice, once forward, and once backward (making it
    non-causal) using :func:`~scipy.signal.filtfilt`; ``phase='forward'`` will apply
    the filter once in the forward (causal) direction using
    :func:`~scipy.signal.lfilter`.

## mne.io.BaseRaw.notch_filter

```python
mne.io.BaseRaw.notch_filter(self, freqs: float | numpy.ndarray | None, picks: str | numpy.ndarray | slice | None = None, filter_length: str | int = 'auto', notch_widths: float | numpy.ndarray | None = None, trans_bandwidth: float = 1.0, n_jobs: int | str | None = None, method: str = 'fir', iir_params: dict | None = None, mt_bandwidth: float | None = None, p_value: float = 0.05, phase: str = 'zero', fir_window: str = 'hamming', fir_design: str = 'firwin', pad: str = 'reflect_limited', skip_by_annotation: str | list[str] | tuple[str, ...] = ('edge', 'bad_acq_skip'), verbose: bool | str | int | None = None) -> Self
```

Notch filter a subset of channels.

Parameters
----------
freqs : float | array of float | None
    Specific frequencies to filter out from data, e.g.,
    ``np.arange(60, 241, 60)`` in the US or ``np.arange(50, 251, 50)``
    in Europe. ``None`` can only be used with the mode
    ``'spectrum_fit'``, where an F test is used to find sinusoidal
    components.
picks : str | array-like | slice | None
    Channels to include. Slices and lists of integers will be interpreted as 
    channel indices. In lists, channel *type* strings (e.g., ``['meg', 
    'eeg']``) will pick channels of those types, channel *name* strings (e.g., 
    ``['MEG0111', 'MEG2623']`` will pick the given channels. Can also be the 
    string values ``'all'`` to pick all channels, or ``'data'`` to pick 
    :term:`data channels`. None (default) will pick all data channels. Note 
    that channels in ``info['bads']`` *will be included* if their names or 
    indices are explicitly provided.

filter_length : str | int
    Length of the FIR filter to use (if applicable):

    ``"auto"`` (default)
        The filter length is chosen based on the size of the transition regions (6.6
        times the reciprocal of the shortest transition band for
        ``fir_window="hamming"`` and ``fir_design="firwin2"``, and half that for
        ``fir_design="firwin"``).
    str
        A human-readable time in units of "s" or "ms" (e.g., ``"10s"`` or ``"5500ms"``)
        will be converted to that number of samples if ``phase="zero"``, or the shortest
        power-of-two length at least that duration for ``phase="zero-double"``.
    int
        Specified length in samples. For ``fir_design="firwin"``, this should not be
        used.

    When ``method=="spectrum_fit"``, this sets the effective window duration over which
    fits are computed. Longer window lengths will give more stable frequency estimates,
    but require (potentially much) more processing and are not able to adapt as well to
    non-stationarities. The default ``"auto"`` corresponds to ``"10s"``.
notch_widths : float | array of float | None
    Width of each stop band (centred at each freq in freqs) in Hz.
    If None, ``freqs / 200`` is used.
trans_bandwidth : float
    Width of the transition band in Hz.
    Only used for ``method='fir'`` and ``method='iir'``.

n_jobs : int | str
    Number of jobs to run in parallel. Can be ``'cuda'`` if ``cupy``
    is installed properly and ``method='fir'``.

method : str
    ``'fir'`` will use overlap-add FIR filtering, ``'iir'`` will use IIR
    forward-backward filtering (via :func:`~scipy.signal.filtfilt`).

iir_params : dict | None
    Dictionary of parameters to use for IIR filtering.
    If ``iir_params=None`` and ``method="iir"``, 4th order Butterworth will be used.
    For more information, see :func:`mne.filter.construct_iir_filter`.
mt_bandwidth : float | None
    The bandwidth of the multitaper windowing function in Hz.
    Only used in 'spectrum_fit' mode.
p_value : float
    P-value to use in F-test thresholding to determine significant
    sinusoidal components to remove when ``method='spectrum_fit'`` and
    ``freqs=None``. Note that this will be Bonferroni corrected for the
    number of frequencies, so large p-values may be justified.

phase : str
    Phase of the filter.
    When ``method='fir'``, symmetric linear-phase FIR filters are constructed
    with the following behaviors when ``method="fir"``:

    ``"zero"`` (default)
        The delay of this filter is compensated for, making it non-causal.
    ``"minimum"``
        A minimum-phase filter will be constructed by decomposing the zero-phase filter
        into a minimum-phase and all-pass systems, and then retaining only the
        minimum-phase system (of the same length as the original zero-phase filter)
        via :func:`scipy.signal.minimum_phase`.
    ``"zero-double"``
        *This is a legacy option for compatibility with MNE <= 0.13.*
        The filter is applied twice, once forward, and once backward
        (also making it non-causal).
    ``"minimum-half"``
        *This is a legacy option for compatibility with MNE <= 1.6.*
        A minimum-phase filter will be reconstructed from the zero-phase filter with
        half the length of the original filter.

    When ``method='iir'``, ``phase='zero'`` (default) or equivalently ``'zero-double'``
    constructs and applies IIR filter twice, once forward, and once backward (making it
    non-causal) using :func:`~scipy.signal.filtfilt`; ``phase='forward'`` will apply
    the filter once in the forward (causal) direction using
    :func:`~scipy.signal.lfilter`.

## mne.io.BaseRaw.resample

```python
mne.io.BaseRaw.resample(self, sfreq: float, *, npad: int | str = 'auto', window: str | tuple = 'auto', stim_picks: list | None = None, n_jobs: int | str | None = None, events: numpy.ndarray | None = None, pad: str = 'auto', method: str = 'fft', verbose: bool | str | int | None = None) -> Union[Self, tuple]
```

Resample all channels.

If appropriate, an anti-aliasing filter is applied before resampling.
See :ref:`resampling-and-decimating` for more information.

.. warning:: The intended purpose of this function is primarily to
             speed up computations (e.g., projection calculation) when
             precise timing of events is not required, as downsampling
             raw data effectively jitters trigger timings. It is
             generally recommended not to epoch downsampled data,
             but instead epoch and then downsample, as epoching
             downsampled data jitters triggers.
             For more, see
             `this illustrative gist
             <https://gist.github.com/larsoner/01642cb3789992fbca59>`_.

             If resampling the continuous data is desired, it is
             recommended to construct events using the original data.
             The event onsets can be jointly resampled with the raw
             data using the 'events' parameter (a resampled copy is
             returned).

Parameters
----------
sfreq : float
    New sample rate to use.

npad : int | str
    Amount to pad the start and end of the data. Can also be ``"auto"`` to use a padding
    that will result in a power-of-two size (can be much faster).

    Only used when ``method="fft"``.

window : str | tuple
    When ``method="fft"``, this is the *frequency-domain* window to use in resampling,
    and should be the same length as the signal; see :func:`scipy.signal.resample`
    for details. When ``method="polyphase"``, this is the *time-domain* linear-phase
    window to use after upsampling the signal; see :func:`scipy.signal.resample_poly`
    for details. The default ``"auto"`` will use ``"boxcar"`` for ``method="fft"`` and
    ``("kaiser", 5.0)`` for ``method="polyphase"``.
stim_picks : list of int | None
    Stim channels. These channels are simply subsampled or
    supersampled (without applying any filtering). This reduces
    resampling artifacts in stim channels, but may lead to missing
    triggers. If None, stim channels are automatically chosen using
    :func:`mne.pick_types`.

n_jobs : int | str
    Number of jobs to run in parallel. Can be ``'cuda'`` if ``cupy``
    is installed properly.
events : 2D array, shape (n_events, 3) | None
    An optional event matrix. When specified, the onsets of the events
    are resampled jointly with the data. NB: The input events are not
    modified, but a new array is returned with the raw instead.

pad : str
    The type of padding to use. When ``method="fft"``, supports 
    all :func:`numpy.pad` ``mode`` options. Can also be ``"reflect_limited"``, which
    pads with a reflected version of each vector mirrored on the first and last values
    of the vector, followed by zeros.
    When ``method="polyphase"``, supports all modes of :func:`scipy.signal.upfirdn`.
    The default ("auto") means ``'reflect_limited'`` for ``method='fft'`` and
    ``'reflect'`` for ``method='polyphase'``.

    .. versionadded:: 0.15

method : str
    Resampling method to use. Can be ``"fft"`` (default) or ``"polyphase"``
    to use FFT-based on polyphase FIR resampling, respectively. These wrap to
    :func:`scipy.signal.resample` and :func:`scipy.signal.resample_poly`, respectively.

    .. versionadded:: 1.7

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

Returns
-------
raw : instance of Raw
    The resampled version of the raw object.
events : array, shape (n_events, 3) | None
    If events are jointly resampled, these are returned with the raw.

See Also
--------
mne.io.Raw.filter
mne.Epochs.resample

Notes
-----
For some data, it may be more accurate to use ``npad=0`` to reduce
artifacts. This is dataset dependent -- check your data!

## mne.io.BaseRaw.set_eeg_reference

```python
mne.io.BaseRaw.set_eeg_reference(self, ref_channels='average', projection=False, ch_type='auto', forward=None, *, joint=False, verbose=None)
```

Specify which reference to use for EEG data.

Use this function to explicitly specify the desired reference for EEG.
This can be either an existing electrode or a new virtual channel.
This function will re-reference the data according to the desired
reference.

Parameters
----------

ref_channels : list of str | str | dict
    Can be:

    - The name(s) of the channel(s) used to construct the reference for
      every channel of ``ch_type``.
    - ``'average'`` to apply an average reference (default)
    - ``'REST'`` to use the Reference Electrode Standardization Technique
      infinity reference :footcite:`Yao2001`.
    - A dictionary mapping names of data channels to (lists of) names of
      reference channels. For example, {'A1': 'A3'} would replace the
      data in channel 'A1' with the difference between 'A1' and 'A3'. To take
      the average of multiple channels as reference, supply a list of channel
      names as the dictionary value, e.g. {'A1': ['A2', 'A3']} would replace
      channel A1 with ``A1 - mean(A2, A3)``.
    - An empty list, in which case MNE will not attempt any re-referencing of
      the data

projection : bool
    If ``ref_channels='average'`` this argument specifies if the
    average reference should be computed as a projection (True) or not
    (False; default). If ``projection=True``, the average reference is
    added as a projection and is not applied to the data (it can be
    applied afterwards with the ``apply_proj`` method). If
    ``projection=False``, the average reference is directly applied to
    the data. If ``ref_channels`` is not ``'average'``, ``projection``
    must be set to ``False`` (the default in this case).

ch_type : list of str | str
    The name of the channel type to apply the reference to.
    Valid channel types are ``'auto'``, ``'eeg'``, ``'ecog'``, ``'seeg'``,
    ``'dbs'``. If ``'auto'``, the first channel type of eeg, ecog, seeg or dbs
    that is found (in that order) will be selected.

    .. versionadded:: 0.19
    .. versionchanged:: 1.2
       ``list-of-str`` is now supported with ``projection=True``.
    .. versionchanged:: 1.13
       ``list-of-str`` with ``projection=False`` and ``ref_channels="average"``
       now applies a per-channel-type reference by default (set ``joint=True``
       for the previous union-of-types behavior).

forward : instance of Forward | None
    Forward solution to use. Only used with ``ref_channels='REST'``.

    .. versionadded:: 0.21

joint : bool
    How to handle list-of-str ``ch_type``. If False (default), the reference is
    computed per channel type (one projector per type when ``projection=True``;
    one average reference subtracted per type when ``projection=False`` and
    ``ref_channels="average"``). If True, a single reference is computed across
    all listed channel types.

    .. versionadded:: 1.2
    .. versionchanged:: 1.13
       Now also applies when ``projection=False``. Previously, the
       ``projection=False`` path silently behaved as if ``joint=True``.

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

Returns
-------
inst : same type as the input data
    Data with EEG channels re-referenced. If ``ref_channels='average'``
    and ``projection=True`` a projection will be added instead of
    directly re-referencing the data.

See Also
--------
mne.set_bipolar_reference : Convenience function for creating bipolar
                        references.

Notes
-----
Some common referencing schemes and the corresponding value for the
``ref_channels`` parameter:

- Average reference:
    A new virtual reference electrode is created by averaging the current
    EEG signal by setting ``ref_channels='average'``. Bad EEG channels are
    automatically excluded if they are properly set in ``info['bads']``.

## mne.io.BaseRaw.interpolate_bads

```python
mne.io.BaseRaw.interpolate_bads(self, reset_bads=True, mode='accurate', origin='auto', method=None, exclude=(), on_bad_position='warn', verbose=None)
```

Interpolate bad MEG and EEG channels.

Operates in place.

Parameters
----------
reset_bads : bool
    If True, remove the bads from info.
mode : str
    Either ``'accurate'`` or ``'fast'``, determines the quality of the
    Legendre polynomial expansion used for interpolation of channels
    using the minimum-norm method.
origin : array-like, shape (3,) | str
    Origin of the sphere in the head coordinate frame and in meters.
    Can be ``'auto'`` (default), which means a head-digitization-based
    origin fit.

    .. versionadded:: 0.17
method : dict | str | None
    Method to use for each channel type.

    - ``"meg"`` channels support ``"MNE"`` (default) and ``"nan"``
    - ``"eeg"`` channels support ``"spline"`` (default), ``"MNE"`` and ``"nan"``
    - ``"fnirs"`` channels support ``"nearest"`` (default) and ``"nan"``
    - ``"ecog"`` channels support ``"spline"`` (default) and ``"nan"``
    - ``"seeg"`` channels support ``"spline"`` (default) and ``"nan"``

    None is an alias for::

        method=dict(meg="MNE", eeg="spline", fnirs="nearest")

    If a :class:`str` is provided, the method will be applied to all channel
    types supported and available in the instance. The method ``"nan"`` will
    replace the channel data with ``np.nan``.

    .. warning::
        Be careful when using ``method="nan"``; the default value
        ``reset_bads=True`` may not be what you want.

    .. versionadded:: 0.21
exclude : list | tuple
    The channels to exclude from interpolation. If excluded a bad
    channel will stay in bads.
on_bad_position : "raise" | "warn" | "ignore"
    What to do when one or more sensor positions are invalid (zero or NaN).
    If ``"warn"`` or ``"ignore"``, channels with invalid positions will be
    filled with :data:`~numpy.nan`.

    .. versionadded:: 1.12

verbose : bool | str | int | None
    Control verbosity of the logging output. If ``None``, use the default
    verbosity level. See the :ref:`logging documentation <tut-logging>` and
    :func:`mne.verbose` for details. Should only be passed as a keyword
    argument.

Returns
-------
inst : same type as the input data
    The modified instance.

Notes
-----
The ``"MNE"`` method uses minimum-norm projection to a sphere and back.

.. versionadded:: 0.9.0
