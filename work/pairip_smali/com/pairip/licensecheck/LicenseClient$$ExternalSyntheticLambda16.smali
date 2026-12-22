.class public final synthetic Lcom/pairip/licensecheck/LicenseClient$$ExternalSyntheticLambda16;
.super Ljava/lang/Object;
.source "D8$$SyntheticClass"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field public final synthetic f$0:Lcom/pairip/licensecheck/LicenseClient;

.field public final synthetic f$1:Landroid/app/PendingIntent;


# direct methods
.method public synthetic constructor <init>(Lcom/pairip/licensecheck/LicenseClient;Landroid/app/PendingIntent;)V
    .registers 3

    .line 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    iput-object p1, p0, Lcom/pairip/licensecheck/LicenseClient$$ExternalSyntheticLambda16;->f$0:Lcom/pairip/licensecheck/LicenseClient;

    iput-object p2, p0, Lcom/pairip/licensecheck/LicenseClient$$ExternalSyntheticLambda16;->f$1:Landroid/app/PendingIntent;

    return-void
.end method


# virtual methods
.method public final run()V
    .registers 2

    .line 0
    iget-object v0, p0, Lcom/pairip/licensecheck/LicenseClient$$ExternalSyntheticLambda16;->f$0:Lcom/pairip/licensecheck/LicenseClient;

    iget-object p0, p0, Lcom/pairip/licensecheck/LicenseClient$$ExternalSyntheticLambda16;->f$1:Landroid/app/PendingIntent;

    invoke-static {v0, p0}, Lcom/pairip/licensecheck/LicenseClient;->$r8$lambda$yxyiE6_QNNSwaaSQpymR3aRFiMI(Lcom/pairip/licensecheck/LicenseClient;Landroid/app/PendingIntent;)V

    return-void
.end method
