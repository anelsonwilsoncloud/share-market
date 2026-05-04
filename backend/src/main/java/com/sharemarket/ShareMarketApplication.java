package com.sharemarket;

import io.quarkus.runtime.Quarkus;
import io.quarkus.runtime.annotations.QuarkusMain;

@QuarkusMain
public class ShareMarketApplication {
    public static void main(String... args) {
        Quarkus.run(args);
    }
}

