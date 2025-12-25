import numpy as np
from tensorflow import keras

(X_train, y_train), (X_test, y_test) = keras.datasets.mnist.load_data()

X_train = X_train.reshape(60000, 784) / 255.0
X_test = X_test.reshape(10000,784) / 255.0

y_train_onehot = np.eye(10)[y_train]
y_test_onehot = np.eye(10)[y_test]

print(f"Training data: {X_train.shape}")    # (60000, 784)
print(f"Training labels: {y_train_onehot.shape}")  # (60000, 10)

X_val = X_train[50000:]
y_val = y_train_onehot[50000:]

X_train = X_train[:50000]
y_train = y_train_onehot[:50000]

# initial weights and bias - initialize bias with zeroes, initialize weights with he initialization
w_layer1 = np.random.randn(128, 784) * np.sqrt(2.0 / 784)
bias_layer1 = np.zeros((128,))

w_layer2 = np.random.randn(64, 128) * np.sqrt(2.0 / 128)
bias_layer2 = np.zeros((64,))

w_output = np.random.randn(10, 64) * np.sqrt(2.0 / 64)
bias_output = np.zeros((10,))

# using mini batches of size 64 - gives us 782 batches
iteration = 0
for epoch in range(1000):
    for mini_batch in range(782):
        X_batch = X_train[mini_batch*64:(mini_batch+1)*64]
        y_batch = y_train[mini_batch*64:(mini_batch+1)*64]
        # forward pass
        z1 = X_batch @ w_layer1.T + bias_layer1
        h1 = np.maximum(z1,0)

        z2 = h1 @ w_layer2.T + bias_layer2
        h2 = np.maximum(z2,0)

        z3 = h2 @ w_output.T + bias_output
        # softmax
        exp_scores = np.exp(z3 - np.max(z3, axis = 1, keepdims = True))
        probs = exp_scores / np.sum(exp_scores, axis = 1, keepdims = True)

        # compute loss - categorical cross entropy
        correct_logprobs = -np.log(probs[range(len(X_batch)), np.argmax(y_batch, axis=1)])
        loss = np.sum(correct_logprobs) / len(X_batch)
        if mini_batch % 100 == 0 and epoch % 100 == 0:
            print(f"Epoch {epoch}, Mini-batch {mini_batch}, Loss: {loss}")
        # backward pass
        delta3 = probs - y_batch
        dW_output = (delta3.T @ h2) / len(X_batch)
        db_output = np.sum(delta3, axis=0) / len(X_batch)
        delta2 = (delta3 @ w_output) * (h2 > 0)
        dW_layer2 = (delta2.T @ h1) / len(X_batch)
        db_layer2 = np.sum(delta2, axis=0) / len(X_batch)
        delta1 = (delta2 @ w_layer2) * (h1 > 0)
        dW_layer1 = (delta1.T @ X_batch) / len(X_batch)
        db_layer1 = np.sum(delta1, axis=0) / len(X_batch)
        
       
       # learning rate schedule - cosine annealing  
        initial_lr = 0.01
        warmup_iterations = 1000
        total_iterations = 1000 * 782  # epochs * batches_per_epoch
        
        if iteration < warmup_iterations:
            learning_rate = initial_lr * (iteration / warmup_iterations)
        else:
            progress = (iteration - warmup_iterations) / (total_iterations - warmup_iterations)
            cosine_decay = np.cos(progress * np.pi)
            learning_rate = initial_lr * (1 + cosine_decay) / 2
        
        iteration += 1
        
        # update weights and biases
        w_output -= learning_rate * dW_output
        bias_output -= learning_rate * db_output
        w_layer2 -= learning_rate * dW_layer2
        bias_layer2 -= learning_rate * db_layer2
        w_layer1 -= learning_rate * dW_layer1
        bias_layer1 -= learning_rate * db_layer1
# evaluate on test set
z1_test = X_test @ w_layer1.T + bias_layer1
h1_test = np.maximum(z1_test,0)
z2_test = h1_test @ w_layer2.T + bias_layer2
h2_test = np.maximum(z2_test,0)
z3_test = h2_test @ w_output.T + bias_output
exp_scores_test = np.exp(z3_test - np.max(z3_test, axis = 1, keepdims = True))
probs_test = exp_scores_test / np.sum(exp_scores_test, axis = 1, keepdims = True)
y_pred = np.argmax(probs_test, axis=1)
accuracy = np.mean(y_pred == y_test)
print(f"Test set accuracy: {accuracy}")
# extract and save weights
np.savez("mnist_model_weights.npz", w_layer1=w_layer1, bias_layer1=bias_layer1,
         w_layer2=w_layer2, bias_layer2=bias_layer2,
         w_output=w_output, bias_output=bias_output)
print("Model weights saved to mnist_model_weights.npz")


            





