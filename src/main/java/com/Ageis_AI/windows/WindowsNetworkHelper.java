package com.Ageis_AI.windows;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

import java.io.File;

@Component
public class WindowsNetworkHelper {

    private static final Logger logger = LoggerFactory.getLogger(WindowsNetworkHelper.class);

    public boolean isWindowsEnvironment() {
        return System.getProperty("os.name").toLowerCase().contains("win");
    }

    public boolean isNpcapInstalled() {
        if (!isWindowsEnvironment()) return false;
        File npcapDll = new File(System.getenv("SystemRoot") + "\\System32\\Npcap\\wpcap.dll");
        File winpcapDll = new File(System.getenv("SystemRoot") + "\\System32\\wpcap.dll");
        boolean installed = npcapDll.exists() || winpcapDll.exists();
        logger.debug("Windows Npcap/WinPcap driver status: {}", installed);
        return installed;
    }
}