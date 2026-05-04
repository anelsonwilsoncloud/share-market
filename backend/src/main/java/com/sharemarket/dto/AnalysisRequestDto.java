package com.sharemarket.dto;

import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import java.util.List;

/**
 * Request body for POST /api/v1/analysis
 */
public class AnalysisRequestDto {

    @NotEmpty(message = "At least 5 ticker symbols must be provided")
    @Size(min = 5, message = "At least 5 ticker symbols must be provided")
    public List<String> tickers;

    @NotNull(message = "Action must be either BUY or SELL")
    public String action; // "BUY" or "SELL"
}

