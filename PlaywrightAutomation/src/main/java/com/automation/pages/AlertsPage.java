package com.automation.pages;

import com.microsoft.playwright.Dialog;
import com.microsoft.playwright.Page;

import java.util.function.Consumer;

public class AlertsPage {

    private Page page;
    private String lastDialogMessage;

    // Locators
    private String jsAlertButton = "button[onclick='jsAlert()']";
    private String jsConfirmButton = "button[onclick='jsConfirm()']";
    private String jsPromptButton = "button[onclick='jsPrompt()']";
    private String resultText = "#result";

    public AlertsPage(Page page) {
        this.page = page;
    }

    /**
     * Clicks the JS Alert button and accepts the dialog.
     * In Playwright, dialog handlers must be registered BEFORE triggering the dialog.
     */
    public void clickJSAlertAndAccept() {
        Consumer<Dialog> handler = dialog -> {
            lastDialogMessage = dialog.message();
            dialog.accept();
        };
        page.onDialog(handler);
        page.locator(jsAlertButton).click();
        page.offDialog(handler);
    }

    /**
     * Clicks the JS Confirm button and accepts the dialog.
     */
    public void clickJSConfirmAndAccept() {
        Consumer<Dialog> handler = dialog -> {
            lastDialogMessage = dialog.message();
            dialog.accept();
        };
        page.onDialog(handler);
        page.locator(jsConfirmButton).click();
        page.offDialog(handler);
    }

    /**
     * Clicks the JS Confirm button and dismisses the dialog.
     */
    public void clickJSConfirmAndDismiss() {
        Consumer<Dialog> handler = dialog -> {
            lastDialogMessage = dialog.message();
            dialog.dismiss();
        };
        page.onDialog(handler);
        page.locator(jsConfirmButton).click();
        page.offDialog(handler);
    }

    /**
     * Clicks the JS Prompt button, enters text, and accepts the dialog.
     */
    public void clickJSPromptAndEnterText(String text) {
        Consumer<Dialog> handler = dialog -> {
            lastDialogMessage = dialog.message();
            dialog.accept(text);
        };
        page.onDialog(handler);
        page.locator(jsPromptButton).click();
        page.offDialog(handler);
    }

    /**
     * Returns the message from the last dialog that was handled.
     */
    public String getLastDialogMessage() {
        return lastDialogMessage;
    }

    public String getResultText() {
        return page.locator(resultText).textContent();
    }
}
